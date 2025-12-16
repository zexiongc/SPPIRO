#ifndef PARKER_VALVE_H
#define PARKER_VALVE_H

#include <Arduino.h>

class Valve {
private:
  int pin;

public:
  Valve(int pin_num);
  Valve();
  void valve_initialize();
  void valve_on_digital();
  void valve_off_digital();
  void valve_pwm(int pwm);
};

#endif