#include "Kresling.h"

Kresling::Kresling(int two_pin_in, int three_pin_in) : as5600_0(&Wire) {
  two_way = Valve(two_pin_in);
  three_way = Valve(three_pin_in);
  pin_two = two_pin_in;
  pin_three = three_pin_in;
}

void Kresling::valve_initialize() {
  pinMode(pin_two, OUTPUT);
  pinMode(pin_three, OUTPUT);
}

void Kresling::air_pump_analog(int pwm_in) {
  three_way.valve_on_digital();
  two_way.valve_pwm(pwm_in);
}

void Kresling::air_atm_analog(int pwm_in) {
  three_way.valve_off_digital();
  two_way.valve_pwm(pwm_in);
}

void Kresling::air_pump_digital() {
  three_way.valve_on_digital();
  two_way.valve_on_digital();
}

void Kresling::air_atm_digital() {
  three_way.valve_off_digital();
  two_way.valve_on_digital();
}

void Kresling::stop() { two_way.valve_off_digital(); }

void Kresling::encoder_initialization() {
  as5600_0.begin(4);
  as5600_0.setDirection(AS5600_CLOCK_WISE);

  for (int i = 0; i < 100; i++) {
    starting_angle += (float)as5600_0.readAngle() * 360 / 4096;
  }
  starting_angle /= 100;
}

float Kresling::read_current_angle() {
  return fmod(
      ((starting_angle - ((float)as5600_0.readAngle() * 360 / 4096)) + 360.0),
      360);
}

void Kresling::go_to_angle(float &Setpoint, float &Input, float &Output,
                           PID &kresPID) {
  double period = 25;
  kresPID.compute();
  double duty_cycle = (double)(abs(Output) / 100 * period);
  double open_time = period * duty_cycle;
  double close_time = period - duty_cycle;

  double cur_time = millis();
  if (abs(Input - Setpoint) >= 0.1) {
    if (Input - Setpoint < 0) {
      while (millis() - cur_time <= open_time) {
        air_pump_digital();
        Input = read_current_angle();
        kresPID.compute();
        duty_cycle = (double)(abs(Output) / 100 * period);
        open_time = period * duty_cycle;
        close_time = period - duty_cycle;
      }

      cur_time = millis();
      Input = read_current_angle();
      kresPID.compute();
      duty_cycle = (double)(abs(Output) / 100 * period);
      open_time = period * duty_cycle;
      close_time = period - duty_cycle;

      while (millis() - cur_time <= close_time) {
        stop();
        kresPID.compute();
        Input = read_current_angle();
        duty_cycle = (double)(abs(Output) / 100 * period);
        open_time = period * duty_cycle;
        close_time = period - duty_cycle;
      }
    } else {

      while (millis() - cur_time <= open_time) {
        air_atm_digital();
        Input = read_current_angle();
        kresPID.compute();
        duty_cycle = (double)(abs(Output) / 100 * period);
        open_time = period * duty_cycle;
        close_time = period - duty_cycle;
      }

      cur_time = millis();
      Input = read_current_angle();
      kresPID.compute();
      duty_cycle = (double)(abs(Output) / 100 * period);
      open_time = period * duty_cycle;
      close_time = period - duty_cycle;

      while (millis() - cur_time <= close_time) {
        stop();
        Input = read_current_angle();
        kresPID.compute();
        duty_cycle = (double)(abs(Output) / 100 * period);
        open_time = period * duty_cycle;
        close_time = period - duty_cycle;
      }
    }
  }

  // if (abs_diff < 1) {
  //   stop();
  //   return;
  // }
  // // Calculate the derivative (rate of change)
  // float derivative = (curr_angle - prev_angle) / 20;
  // ; // Assume a 0.1s loop interval (adjust as needed)

  // // Calculate time_open using both P and D terms
  // double time_open = 0.7 * map(abs_diff, 0, 180, 3.5, 5);

  // double time_close = 0.68 * map(abs_diff, 0, 180, 3.5, 5);

  // // Constrain time_open to positive values only
  // time_open = max(0, time_open);

  // if (curr_angle - angle_in < 0) {
  //   unsigned long startTime = millis();
  //   while (millis() - startTime < 3) {
  //     air_pump_analog(180); // Start air pump at 255 PWM
  //     curr_angle = read_current_angle();
  //     abs_diff = abs(curr_angle - angle_in);

  //     if (abs_diff < 1) {
  //       stop();
  //       return;
  //     }
  //   }
  //   stop();
  //   // while (millis() - startTime < 2) {
  //   //   stop();
  //   // }

  // } else if (curr_angle - angle_in > 0) {
  //   unsigned long startTime = millis();
  //   while (millis() - startTime < 3) {
  //     air_atm_analog(160); // Start air atm at 255 PWM
  //     curr_angle = read_current_angle();

  //     abs_diff = abs(curr_angle - angle_in);

  //     if (abs_diff < 1) {
  //       stop();
  //       return;
  //     }
  //   }
  //   stop();
  //   curr_angle = read_current_angle();
  //   abs_diff = abs(curr_angle - angle_in);

  //   if (abs_diff < 1) {
  //     stop();
  //     return;
  //   }

  //   // while (millis() - startTime < 2) {
  //   //   stop();
  //   // }
  // } else {
  //   stop();
  // }

  // // Update the previous angle for the next iteration
  // prev_angle = curr_angle;
}
