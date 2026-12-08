// Hardware constants for the ESP32. Values are placeholders. 
// values come from python/calibrate.
#pragma once
#include <stdint.h>

constexpr int NUM_JOINTS = 6;  // base, shoulder, elbow, wrist_pitch, wrist_roll, gripper

struct JointConfig {
  int pin;          // servo signal GPIO
  float centerDeg;  // joint angle when the servo gets PULSE_CENTER
  float usPerDeg;   // pulse change per joint degree; negative if the servo turns the opposite way
  int encChannel;   // TCA9548A channel of this joint's AS5600, or -1 if none
  int encDir;       // +1 or -1: whether encoder counts increase with the joint angle
  int encZeroRaw;   // raw encoder reading (0..4095) when the joint is at 0 deg
};

// 180 deg servo: 2000 us / 180 deg = 11.11 us/deg. 270 deg servo: 2000 / 270 = 7.41 us/deg.
// centerDeg values match the midpoints of JOINT_LIMITS in python/config.py.
const JointConfig JOINTS[NUM_JOINTS] = {
    // pin  centerDeg  usPerDeg  encCh  encDir  encZeroRaw
    {13,    0.0f,     7.407f,   0,     1,      0},   // base (DS3235, 270 deg)
    {14,   80.0f,    11.111f,   1,     1,      0},   // shoulder (DS3235)
    {27,  -80.0f,    11.111f,   2,     1,      0},   // elbow (DS3218)
    {26,  -50.0f,    11.111f,   3,     1,      0},   // wrist_pitch (MG996R)
    {25,    0.0f,    11.111f,  -1,     1,      0},   // wrist_roll (MG90S), no encoder
    {33,   90.0f,    11.111f,  -1,     1,      0},   // gripper (SG92R): angle = plain servo angle, no encoder
};

constexpr int PULSE_MIN = 500;  // us
constexpr int PULSE_CENTER = 1500;
constexpr int PULSE_MAX = 2500;

// Released = LOW. Pressed (or a broken wire) 
constexpr int ESTOP_PIN = 32;

constexpr long BAUD_RATE = 115200;
constexpr int CONTROL_PERIOD_MS = 20;  // encoder correction loop runs at 50 Hz

// Encoder correction (integral control): how fast the correction grows per degree of error per second,
// and the most it may ever add. Tune on the real arm.
constexpr float KI = 2.0f;
constexpr float MAX_CORRECTION_DEG = 10.0f;

// I2C (default ESP32 pins: SDA 21, SCL 22)
constexpr uint8_t MUX_ADDR = 0x70;  // TCA9548A
constexpr uint8_t AS5600_ADDR = 0x36;
constexpr uint8_t AS5600_RAW_ANGLE_REG = 0x0C;  // 12-bit angle, high byte at 0x0C, low byte at 0x0D
