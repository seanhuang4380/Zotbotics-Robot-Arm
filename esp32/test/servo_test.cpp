#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// PCA9685 default I2C address
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

// Servo configuration
const int SERVO_CHANNEL = 0;
const int SERVO_MIN = 110;
const int SERVO_MAX = 500;

// Convert angle to PCA9685 pulse count
int angleToPulse(int angle) {
    return map(angle, 0, 180, SERVO_MIN, SERVO_MAX);
}

void moveServo(int angle) {
    int pulse = angleToPulse(angle);

    pwm.setPWM(SERVO_CHANNEL, 0, pulse);

    Serial.print("Moving servo to ");
    Serial.print(angle);
    Serial.println(" degrees");
}

void setup() {
    Serial.begin(115200);

    Wire.begin(21, 22);

    pwm.begin();
    pwm.setPWMFreq(50);

    delay(500);

    Serial.println("Servo test started");

    moveServo(90);
}

void loop() {
    moveServo(60);
    delay(2000);

    moveServo(90);
    delay(2000);

    moveServo(120);
    delay(2000);
}
