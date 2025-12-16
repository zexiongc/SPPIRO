#include <bluefruit.h>
#include <Wire.h>
#include "NRF52_ISR_Servo.h"
#include <Kresling.h>
#include <Wire.h>
#include "Adafruit_MPR121.h"
#include <math.h>

#define SERVICE_UUID  "12345678-1234-1234-1234-123456789abc"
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

int anchor_MUX0 = 0;
int  anchor_MUX1 = 1;

// Anchor servos
#define MIN_MICROS   1000
#define MAX_MICROS   2000
#define ANCHOR_PIN1  D0
#define ANCHOR_PIN2  D1
int anchor_index1, anchor_index2;

Kresling k1(twoway_1, threeway_1);
Kresling k2(twoway_2, threeway_2);
Kresling k3(twoway_3, threeway_3);
// for mux
Kresling anchor1(20,20);
Kresling anchor0 (21,21);

// control input
double ac_angle1, ac_angle2, ac_angle3,send_signal;
int    anchor1_pwm, anchor2_pwm;

// globals to remember wrap state


float max_angle = 152.84;
float max_raw =  174240;
// helpers
void tcaselect(uint8_t i) {
  if (i > 7) return;
  Wire.beginTransmission(TCAADDR);
  Wire.write(1 << i);
  Wire.endTransmission();
}




BLEService customService(SERVICE_UUID);
BLECharacteristic customCharacteristic(CHARACTERISTIC_UUID);

double receiveValues[6] = {0,0,0,1500,1500,0};


//BLE callbacks
void connectCallback(uint16_t){}
void disconnectCallback(uint16_t,uint8_t){ startAdvertising();}

void startAdvertising(){
  Bluefruit.Advertising.addFlags (BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower ();
  Bluefruit.Advertising.addService (customService);
  Bluefruit.ScanResponse.addName ();
  Bluefruit.Advertising.start ();
}


void writeCallback( uint16_t conn_hdl, BLECharacteristic* chr, uint8_t* data, uint16_t len) {
  if (len == sizeof(receiveValues))
  {
    //copy incoming data to receivedValues[]
    memcpy (receiveValues, data, len);
  }
}




float raw_prev0,raw_prev1;    // previous reading, in [0,1)
float raw_now0,raw_now1;     // new reading, in [0,1)
static float total_rev0,total_rev1 = 0;  // running total of revolutions

float anchor_angle0, anchor_angle1 = 0.0;


void setup() {
  // put your setup code here, to run once:
  Serial.begin(115200);
  Wire.begin();

  // BLE init
  Bluefruit.begin();
  Bluefruit.setName("XIAO BLE");
  Bluefruit.setTxPower(4);
  Bluefruit.Periph.setConnectCallback (connectCallback);
  Bluefruit.Periph.setDisconnectCallback (disconnectCallback);
  customService.begin();
  customCharacteristic.setProperties   (CHR_PROPS_READ | CHR_PROPS_WRITE | CHR_PROPS_NOTIFY);
  customCharacteristic.setPermission   (SECMODE_OPEN, SECMODE_OPEN);
  customCharacteristic.setFixedLen     (sizeof(receiveValues));
  customCharacteristic.setWriteCallback(writeCallback);
  customCharacteristic.begin();
  startAdvertising();

  delay(100);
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

  // tcaselect(anchor_MUX0); anchor0.encoder_initialization();
  // delay(100);
  // raw_prev0 = anchor0.read_raw_angle();    // previous reading, in [0,1)
  // raw_now0 = anchor0.read_raw_angle();     // new reading, in [0,1)

  tcaselect(anchor_MUX1); anchor1.encoder_initialization();
  delay(100);
  raw_prev1 = anchor1.read_raw_angle();
  raw_now1 = anchor1.read_raw_angle();

}

void loop() {
  // put your main code here, to run repeatedly:
  ac_angle1 = receiveValues[0];
  ac_angle2 = receiveValues[1];
  ac_angle3 = receiveValues[2];
  anchor1_pwm = (int)receiveValues[3];
  anchor2_pwm = (int)receiveValues[4];
  send_signal = receiveValues[5];

  // 2) Drive anchors
  NRF52_ISR_Servos.writeMicroseconds(anchor_index1, anchor1_pwm);
  NRF52_ISR_Servos.writeMicroseconds(anchor_index2, anchor2_pwm);


  
  // 3) Actuate Kresling (no PID)
  if      (ac_angle1 ==  1) { k1.w3_pump(); k1.w2_on();  }
  else if (ac_angle1 == -1) { k1.w3_air();  k1.w2_on();  }
  else                       { k1.w2_off();               }

  if      (ac_angle2 ==  1) { k2.w3_pump(); k2.w2_on();  }
  else if (ac_angle2 == -1) { k2.w3_air();  k2.w2_on();  }
  else                       { k2.w2_off();               }

  if      (ac_angle3 ==  1) { k3.w3_pump(); k3.w2_on();  }
  else if (ac_angle3 == -1) { k3.w3_air();  k3.w2_on();  }
  else                       { k3.w2_off();               }

  tcaselect(Kres1_MUX);
  float kre1 = (float)k1.read_current_angle();
  tcaselect(Kres2_MUX);
  float kre2 = (float)k2.read_current_angle();
  tcaselect(Kres3_MUX);
  float kre3 = (float)k3.read_current_angle();




  // tcaselect(anchor_MUX0);
  // raw_now0 = anchor0.read_raw_angle();
  // float delta0 = raw_now0 - raw_prev0;
  tcaselect(anchor_MUX1);
  raw_now1 = anchor1.read_raw_angle();
  float delta1 = raw_now1 - raw_prev1;



    // // detect wrap-around (threshold = 0.5 works if you sample fast enough)
    // if (delta0 > +0.5f) {
    //     // jumped backward across 0 → e.g. 0.98 → 0.02  gives delta = -0.96
    //     delta0 -= 1.0f;  
    // } else if (delta0 < -0.5f) {
    //     // jumped forward across 1 → e.g. 0.02 → 0.98  gives delta = +0.96
    //     delta0 += 1.0f;
    // }

        // detect wrap-around (threshold = 0.5 works if you sample fast enough)
    if (delta1 > +0.5f) {
        // jumped backward across 0 → e.g. 0.98 → 0.02  gives delta = -0.96
        delta1 -= 1.0f;  
    } else if (delta1 < -0.5f) {
        // jumped forward across 1 → e.g. 0.02 → 0.98  gives delta = +0.96
        delta1 += 1.0f;
    }

    // accumulate
    // total_rev0 += delta0;
    total_rev1 += delta1;  
    // raw_prev0 = raw_now0;
    raw_prev1 = raw_now1;

    // anchor_angle0 = -mapFloat(total_rev0*360.0,0,max_raw,0.0,max_angle);
    anchor_angle1 = -mapFloat(total_rev1*360.0,0,max_raw,0.0,max_angle);



  Serial.print(anchor_angle0); Serial.print(" ");
  Serial.println(anchor_angle1);
  if (send_signal)
  {
    bool dummy1 = true;
    bool dummy2 = true;
    bool dummy3 = false;
    bool dummy4 = false;

    uint8_t packet[20];
    memcpy(packet , &kre1, sizeof(float));
    memcpy(packet + 4, &kre2, sizeof(float));
    memcpy(packet + 8, &kre3, sizeof(float));
    memcpy(packet + 12, &anchor_angle0, sizeof(float));
    packet[16] = dummy1;
    packet[17] = dummy2;
    packet[18] = dummy3;      
    packet[19] = dummy4;
    customCharacteristic.notify(packet, sizeof(packet));
  }
}

float mapFloat(float x, 
               float in_min, float in_max, 
               float out_min, float out_max) {
  return (x - in_min) * (out_max - out_min)
         / (in_max - in_min) + out_min;
}


