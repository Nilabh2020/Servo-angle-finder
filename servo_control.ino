#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

#define SERVOMIN 150
#define SERVOMAX 600

void setup() {
  Serial.begin(9600);
  pwm.begin();
  pwm.setPWMFreq(60);
  Serial.println("Ready");
}

void loop() {
  if (Serial.available() > 0) {
    String input = Serial.readStringUntil('\n');
    input.trim();

    int commaIndex = input.indexOf(',');
    if (commaIndex > 0) {
      int channel = input.substring(0, commaIndex).toInt();
      int angle = input.substring(commaIndex + 1).toInt();

      if (channel >= 0 && channel <= 15 && angle >= 0 && angle <= 180) {
        int pulse = map(angle, 0, 180, SERVOMIN, SERVOMAX);
        pwm.setPWM(channel, 0, pulse);
      }
    }

    while(Serial.available() > 0) {
      Serial.read();
    }
  }
}