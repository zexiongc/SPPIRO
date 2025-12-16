#include <Kresling.h>
#include "NRF52_ISR_Servo.h"

#define twoway_1 3
#define twoway_2 7
#define twoway_3 8

//2 way valve pin definition
#define treeway_1 2
#define treeway_2 6
#define treeway_3 9
//anchor1
#define ANCHOR_PIN1       D0
//anchor2
#define ANCHOR_PIN2       D1

#define MIN_MICROS        1000
#define MAX_MICROS        2000

Kresling k1 = Kresling(twoway_1, treeway_1);
Kresling k2 = Kresling(twoway_2, treeway_2);
Kresling k3 = Kresling(twoway_3, treeway_3);

int anchor_index1;
int anchor_index2;

void setup() {
  // put your setup code here, to run once:
  Serial.begin(115200);
  anchor_index1 = NRF52_ISR_Servos.setupServo(ANCHOR_PIN1, MIN_MICROS, MAX_MICROS);
  anchor_index2 = NRF52_ISR_Servos.setupServo(ANCHOR_PIN2, MIN_MICROS, MAX_MICROS);
  delay(1000);
  k1.valve_initialize();
  k2.valve_initialize();
  k3.valve_initialize();

  Serial.println("Count down in 10 secs");
  delay(1000);
    //initialize
    all_kres_elong();
    anchor_top_stop();
    anchor_bottom_stop();
    delay(3000);
    anchor_top_close();
    anchor_bottom_close();
  delay(10000);
    

}

void loop() {
  // put your main code here, to run repeatedly:
    // climb_up();
    anchor_top_open();
    delay(2500);
    anchor_bottom_close();
    delay(1000);
    all_kres_shrink();
    delay(4500);
    anchor_bottom_open();
    delay(2500);
    anchor_top_close();
    delay(1500);
    all_kres_elong();
    delay(1500);


  // // climb back
  //   anchor_bottom_open();
  //   delay(2500);
  //   anchor_top_close();
  //   delay(1000);
  //   all_kres_shrink();
  //   delay(4500);
  //   anchor_top_open();
  //   delay(2500);
  //   anchor_bottom_close();
  //   delay(1500);
  //   all_kres_elong();
  //   delay(1500);

}

// void climb_up()
// {

//     anchor_top_open();
//     delay(1000);

//     anchor_bottom_close();
//     anchor_top_open();
//     delay(500);
//     anchor_top_stop();
//     delay(1000);
    

//     all_kres_shrink();
//     delay(500);
//     anchor_bottom_stop();
//     delay(4000);

//     anchor_bottom_open();
//     delay(900);
//     anchor_bottom_stop();
    
//     anchor_bottom_open();
//     delay(500);
//     anchor_top_close();
//     delay(500);
//     anchor_bottom_stop();
    
//     delay(1000);
//     anchor_top_stop();

//     all_kres_elong();
//     delay(2000);


    
    
// }

void anchor_top_close()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1350);
}

// void anchor_top_open_w()
// {
//     NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1600);
// }

// void anchor_top_open_s()
// {
//     NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1750);
// }

void anchor_top_stop()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1500);
}
void anchor_top_open()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1900);
}

// void anchor_top_close_w()
// {
//     NRF52_ISR_Servos.writeMicroseconds(anchor_index1,1400);
// }

void anchor_bottom_close()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1300);

}

// void anchor_bottom_open_w()
// {
//     NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1600);
// }

// void anchor_bottom_open_s()
// {
//     NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1850);
// }

void anchor_bottom_stop()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1500);
}

void anchor_bottom_open()
{
    NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1900);
}

// void anchor_bottom_close_w()
// {
//     NRF52_ISR_Servos.writeMicroseconds(anchor_index2,1400);
// }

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
