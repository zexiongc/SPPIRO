#include "Parker_valve.h"

Valve::Valve(int pin_num) { pin = pin_num; }
Valve::Valve() { pin = -1; }

void Valve::valve_initialize() { pinMode(pin, OUTPUT); }

void Valve::valve_on_digital() { digitalWrite(pin, HIGH); }

void Valve::valve_off_digital() { digitalWrite(pin, LOW); }

void Valve::valve_pwm(int pwm) { analogWrite(pin, pwm); }