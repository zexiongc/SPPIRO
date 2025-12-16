#ifndef KRESLING_H
#define KRESLING_H

#include <Arduino.h>
#include <PID_v1.h>
#include <Wire.h>

class Kresling {
private:
  int pin_two;
  int pin_three;
  float starting_angle = 0.0;

public:
  Kresling(int two_pin_in, int three_pin_in);
  void valve_initialize();
  void air_pump_analog(int pwm_in);
  void air_atm_analog(int pwm_in);
  void air_pump_digital();
  void air_atm_digital();
  void stop();
  void encoder_initialization();
  double read_current_angle();
  void go_to_angle(double Setpoint, double Input, double Output, PID &kresPID);
};

#endif
