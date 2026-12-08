// Arm controller: receives joint targets from the host over USB serial, drives the servos,
// and nudges each servo using its AS5600 encoder until the measured angle matches the target.
//
// Protocol: one command per line, exactly one reply line per command.
//   J a0 a1 a2 a3 a4 g   joint targets in degrees (gripper last)  -> OK
//   R                    measured joint angles (nan = no encoder) -> A a0 a1 a2 a3 a4 g
//   E                    raw encoder counts (-1 = no encoder)     -> E r0 r1 r2 r3 r4 r5
//   P j us               raw pulse to joint j, pauses correction  -> OK   (calibration only)
//   anything invalid                                              -> ERR <reason>
//
// E-stop: the button cuts servo power in hardware. While it's pressed, the firmware also stops all
// pulses and answers J/P with "ERR ESTOP". Servos stay limp until command received

#include <Arduino.h>
#include <Wire.h>
#include <ESP32Servo.h>
#include "config.h"

Servo servos[NUM_JOINTS];
float target[NUM_JOINTS];
float correction[NUM_JOINTS];
bool active[NUM_JOINTS]; // active high
bool manual[NUM_JOINTS];  // set by P: joint is under raw-pulse control, correction paused
String lineBuffer;
unsigned long lastTick = 0;

// True while the e-stop is pressed (or broken wire).
bool estopPressed() {
  return digitalRead(ESTOP_PIN) == HIGH;
}

// Stop all PWM output so every servo goes limp, and reset the encoder corrections.
void stopAllServos() {
  for (int j = 0; j < NUM_JOINTS; j++) {
    if (active[j]) servos[j].detach();
    active[j] = false;
    correction[j] = 0;
  }
}

// Send pulse width `us` (clamped to PULSE_MIN..PULSE_MAX) to joint j, attaching the servo on first use.
void writePulse(int j, int us) {
  us = constrain(us, PULSE_MIN, PULSE_MAX);
  if (!active[j]) {
    servos[j].setPeriodHertz(50);
    servos[j].attach(JOINTS[j].pin, PULSE_MIN, PULSE_MAX);
    active[j] = true;
  }
  servos[j].writeMicroseconds(us);
}

// Command joint j to 'deg' degrees
void writeAngle(int j, float deg) {
  writePulse(j, PULSE_CENTER + (deg - JOINTS[j].centerDeg) * JOINTS[j].usPerDeg);
}

// Raw AS5600 reading for joint j via the I2C mux; -1 if no encoder or the read fails.
int readRawEncoder(int j) {
  int ch = JOINTS[j].encChannel;
  if (ch < 0) return -1;

  Wire.beginTransmission(MUX_ADDR);
  Wire.write(1 << ch);
  if (Wire.endTransmission() != 0) return -1;

  Wire.beginTransmission(AS5600_ADDR);
  Wire.write(AS5600_RAW_ANGLE_REG);
  if (Wire.endTransmission(false) != 0) return -1;  // false = repeated start, keep the bus
  if (Wire.requestFrom(AS5600_ADDR, (uint8_t)2) != 2) return -1;
  int high = Wire.read();
  int low = Wire.read();
  return ((high & 0x0F) << 8) | low;
}

// Measured angle of joint j in degrees (-180..180); NAN if no encoder or the read fails.
float readJointAngle(int j) {
  int raw = readRawEncoder(j);
  if (raw < 0) return NAN;
  float deg = JOINTS[j].encDir * (raw - JOINTS[j].encZeroRaw) * 360.0f / 4096.0f;
  while (deg >= 180.0f) deg -= 360.0f;
  while (deg < -180.0f) deg += 360.0f;
  return deg;
}

// One step of the integral correction loop: nudge each encoder-equipped joint toward its target.
void updateCorrection(float dt) {
  for (int j = 0; j < NUM_JOINTS; j++) {
    if (!active[j] || manual[j]) continue;
    float measured = readJointAngle(j);
    if (isnan(measured)) continue;  // no encoder: open loop
    correction[j] += KI * (target[j] - measured) * dt;
    correction[j] = constrain(correction[j], -MAX_CORRECTION_DEG, MAX_CORRECTION_DEG);
    writeAngle(j, target[j] + correction[j]);
  }
}

// Parse and run one protocol line; always replies with exactly one line.
void handleCommand(String line) {
  line.trim();
  if (line.length() == 0) return;
  const char* args = line.c_str() + 1;

  if ((line[0] == 'J' || line[0] == 'P') && estopPressed()) {
    Serial.println("ERR ESTOP");
    return;
  }

  switch (line[0]) {
    case 'J': {
      float v[NUM_JOINTS];
      if (sscanf(args, "%f %f %f %f %f %f", &v[0], &v[1], &v[2], &v[3], &v[4], &v[5]) != NUM_JOINTS) {
        Serial.println("ERR J needs 6 values");
        return;
      }
      for (int j = 0; j < NUM_JOINTS; j++) {
        target[j] = v[j];
        manual[j] = false;
        writeAngle(j, target[j] + correction[j]);
      }
      Serial.println("OK");
      break;
    }
    case 'R':
      Serial.print("A");
      for (int j = 0; j < NUM_JOINTS; j++) {
        Serial.print(" ");
        Serial.print(readJointAngle(j), 2);
      }
      Serial.println();
      break;
    case 'E':
      Serial.print("E");
      for (int j = 0; j < NUM_JOINTS; j++) {
        Serial.print(" ");
        Serial.print(readRawEncoder(j));
      }
      Serial.println();
      break;
    case 'P': {
      int j, us;
      if (sscanf(args, "%d %d", &j, &us) != 2 || j < 0 || j >= NUM_JOINTS) {
        Serial.println("ERR P needs joint index and pulse");
        return;
      }
      manual[j] = true;
      writePulse(j, us);
      Serial.println("OK");
      break;
    }
    default:
      Serial.println("ERR unknown command");
  }
}

// Start serial and I2C, and set up the e-stop input. Servos stay detached until the first command.
void setup() {
  Serial.begin(BAUD_RATE);
  Wire.begin();
  pinMode(ESTOP_PIN, INPUT_PULLUP);
}

// Each pass: check the e-stop, handle any complete command lines, and run the correction loop every CONTROL_PERIOD_MS.
void loop() {
  if (estopPressed()) stopAllServos();

  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      handleCommand(lineBuffer);
      lineBuffer = "";
    } else {
      lineBuffer += c;
    }
  }

  unsigned long now = millis();
  if (now - lastTick >= CONTROL_PERIOD_MS) {
    updateCorrection((now - lastTick) / 1000.0f);
    lastTick = now;
  }
}
