#include <bluefruit.h>
#include "NRF52_ISR_Servo.h"
#include <Kresling.h>
#include <Wire.h>
#include "Adafruit_MPR121.h"
#include <math.h>

// BLE service/char UUIDs
#define SERVICE_UUID           "12345678-1234-1234-1234-123456789abc"
#define CHARACTERISTIC_UUID    "87654321-4321-4321-4321-abcdefabcdef"

// I2C multiplexer address
#define TCAADDR 0x70

// Valve & multiplexer channels
#define twoway_1   3
#define twoway_2   7
#define twoway_3   8
#define threeway_1 2
#define threeway_2 6
#define threeway_3 9

int Kres1_MUX = 3;
int Kres2_MUX = 4;
int Kres3_MUX = 2;

// Anchor servos
#define MIN_MICROS   1000
#define MAX_MICROS   2000
#define ANCHOR_PIN1  D0
#define ANCHOR_PIN2  D1
int anchor_index1, anchor_index2;

// BLE service & characteristic
BLEService       customService(SERVICE_UUID);
BLECharacteristic customCharacteristic(CHARACTERISTIC_UUID);
double            receivedValues[5] = {0,0,0,1500,1500};
// Kresling actuators
Kresling k1(twoway_1, threeway_1);
Kresling k2(twoway_2, threeway_2);
Kresling k3(twoway_3, threeway_3);



// Capacitive sensor
Adafruit_MPR121 cap = Adafruit_MPR121();
double reference_C[6];

// Control inputs
double ac_angle1, ac_angle2, ac_angle3;
int    anchor1_pwm, anchor2_pwm;

int auto_signal = 0;
int prev_ac_angle1 = 0; 
// --- Helpers ----------------------------------------------------------------
void tcaselect(uint8_t i) {
  if (i > 7) return;
  Wire.beginTransmission(TCAADDR);
  Wire.write(1 << i);
  Wire.endTransmission();
}

double get_true(double capIn)
{
  return 0.00002*pow(capIn,3)+0.0121 * pow(capIn,2) - 2.2006*capIn + 150.64;
}

// --- BLE callbacks ----------------------------------------------------------
void connectCallback(uint16_t) {}
void disconnectCallback(uint16_t, uint8_t) { startAdvertising(); }

void startAdvertising() {
  Bluefruit.Advertising.addFlags      (BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower    ();
  Bluefruit.Advertising.addService    (customService);
  Bluefruit.ScanResponse.addName      ();
  Bluefruit.Advertising.start         ();
}

void writeCallback( uint16_t conn_hdl,
                    BLECharacteristic* chr,
                    uint8_t* data,
                    uint16_t len ) 
{
  // Serial.print("Got write, len=");
  // Serial.println(len);
  if (len == sizeof(receivedValues)) {
    memcpy(receivedValues, data, len);
    // Print the first two values so we know it arrived
    // Serial.print("  angles: ");
    // Serial.print(receivedValues[0]);  
    // Serial.print(", ");  
    // Serial.println(receivedValues[1]);
  }
}


// --- Setup ------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  Wire.begin();

  // BLE init
  Bluefruit.begin();
  Bluefruit.setName("XIAO BLE");
   Bluefruit.setTxPower(4);
  Bluefruit.Periph.setConnectCallback    (connectCallback);
  Bluefruit.Periph.setDisconnectCallback (disconnectCallback);
  customService.begin();
  customCharacteristic.setProperties   (CHR_PROPS_READ | CHR_PROPS_WRITE | CHR_PROPS_NOTIFY);
  customCharacteristic.setPermission   (SECMODE_OPEN, SECMODE_OPEN);
  customCharacteristic.setFixedLen     (sizeof(receivedValues));
  customCharacteristic.setWriteCallback(writeCallback);
  customCharacteristic.begin();
  startAdvertising();

  // Anchor servos
  anchor_index1 = NRF52_ISR_Servos.setupServo(ANCHOR_PIN1, MIN_MICROS, MAX_MICROS);
  anchor_index2 = NRF52_ISR_Servos.setupServo(ANCHOR_PIN2, MIN_MICROS, MAX_MICROS);

  // Kresling valves
  k1.valve_initialize(); k2.valve_initialize(); k3.valve_initialize();
  k1.w3_air(); k1.w2_on();
  k2.w3_air(); k2.w2_on();
  k3.w3_air(); k3.w2_on();
  delay(10000);  // let valves finish init

  // Encoder init
  tcaselect(Kres1_MUX); k1.encoder_initialization();
  tcaselect(Kres2_MUX); k2.encoder_initialization();
  tcaselect(Kres3_MUX); k3.encoder_initialization();

  // MPR121 init & baseline
  tcaselect(7);
  if (!cap.begin(0x5A)) {
    Serial.println("MPR121 not found, check wiring?");
    while (1);
  }
  delay(100);

  for (int i = 0; i < 6; i++) {
    reference_C[i] = get_true(cap.filteredData(i));
  }
}

// --- Main loop --------------------------------------------------------------
void loop() {
  // 1) Read BLE control inputs
  ac_angle1 = receivedValues[0];
  ac_angle2  = receivedValues[1];
  ac_angle3  = receivedValues[2];
  anchor1_pwm = (int)receivedValues[3];
  anchor2_pwm = (int)receivedValues[4];


  // Serial.print(ac_angle1); Serial.print(" ");
  // Serial.println(auto_signal);

  if (ac_angle1 == 1 && prev_ac_angle1 ==0) {
    auto_signal = !auto_signal;  // Toggle
  }

// Update previous state
  prev_ac_angle1 = ac_angle1;
  // 2) Drive anchors
  NRF52_ISR_Servos.writeMicroseconds(anchor_index1, anchor1_pwm);
  NRF52_ISR_Servos.writeMicroseconds(anchor_index2, anchor2_pwm);

  Serial.print(ac_angle1); Serial.print(" ");
  Serial.print(ac_angle2); Serial.print(" ");
  Serial.print(ac_angle3); Serial.print(" ");
  Serial.print(anchor1_pwm); Serial.print(" ");
  Serial.println(anchor2_pwm);
  if (auto_signal)
    auto_run();
  
}

void auto_run()
{
    // anchor_top_open_s();
    // delay(600);

    anchor_bottom_close_w();
    anchor_top_open_w();
    delay(1000);
    anchor_bottom_stop();
    // anchor_top_stop();
    // delay(500);
  
    all_kres_shrink();
    delay(3200);
    // anchor_bottom_stop();
    // delay(3200);

    anchor_bottom_open_w();
    delay(800);
    
    // anchor_bottom_open_w();
    // delay(300);
    anchor_top_close_w();
    delay(1100);
    // anchor_bottom_stop();
    
    // delay(600);
    anchor_top_stop();

    all_kres_elong();
    delay(1500);
}


void anchor_top_open_w()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1650);
}

void anchor_top_open_s()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1700);
}

void anchor_top_stop()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1500);
}
void anchor_top_close()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1350);
}

void anchor_top_close_w()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1200);
}

void anchor_bottom_open()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1650);

}

void anchor_bottom_open_w()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1650);
}

void anchor_bottom_open_s()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1700);
}

void anchor_bottom_stop()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1500);
}

void anchor_bottom_close()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1150);
}

void anchor_bottom_close_w()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1150);
}

void all_kres_shrink()
{
  k1.w3_pump();
  k1.w2_on();
  k2.w3_pump();
  k2.w2_on();
  k3.w3_pump();
  k3.w2_on();
}

void all_kres_elong()
{
  k1.w3_air();
  k1.w2_on();
  k2.w3_air();
  k2.w2_on();
  k3.w3_air();
  k3.w2_on();
}

void all_kres_stop()
{

  k1.w2_off();
  k2.w2_off();
  k3.w2_off();
}

