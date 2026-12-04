"""Connection to the ESP32 over USB serial
Protocol is documented at the top of esp32/src/main.cpp. Angles are degrees in the joint order
of config.JOINT_ORDER; the gripper is sent separately as a plain servo angle.
"""
import time
import serial
import config


class SerialArm:
    def __init__(self, port=config.SERIAL_PORT, baud=config.BAUD_RATE):
        self.conn = serial.Serial(port, baud, timeout=1)
        time.sleep(2)  # opening the port resets the ESP32; wait for it to boot
        self.conn.reset_input_buffer()
        self.last_angles = list(config.HOME_ANGLES)

    def _send(self, line):
        self.conn.write((line + "\n").encode())
        reply = self.conn.readline().decode().strip()
        if not reply or reply.startswith("ERR"):
            raise RuntimeError(f"ESP32 replied {reply!r} to {line!r}")
        return reply

    def move(self, angles, gripper):
        self._send("J " + " ".join(f"{a:.2f}" for a in [*angles, gripper]))
        self.last_angles = list(angles)

    def read_angles(self):
        """Measured joint angles from the encoders; nan for joints without one."""
        return [float(v) for v in self._send("R").split()[1:6]]

    # Calibration only
    def set_pulse(self, joint, us):
        self._send(f"P {joint} {int(us)}")

    def read_raw_encoders(self):
        return [int(v) for v in self._send("E").split()[1:]]


class MockArm:
    """Stand-in for SerialArm: instantly reaches whatever it's commanded."""

    def __init__(self):
        self.last_angles = list(config.HOME_ANGLES)
        self.gripper = config.GRIPPER_OPEN

    def move(self, angles, gripper):
        self.last_angles = list(angles)
        self.gripper = gripper

    def read_angles(self):
        return list(self.last_angles)
