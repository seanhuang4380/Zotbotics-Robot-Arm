"""Interactive calibration of one joint. Needs the real arm connected.
Usage (from python/):  python calibrate.py <joint index 0-5>
Move the joint to two known angles (e.g. 0 and 90 deg);
Put printed values in config.h.
"""
import sys

from hardware.arm import SerialArm


def compute_calibration(angle1, pulse1, raw1, angle2, pulse2, raw2):
    """Two (joint angle, pulse, raw encoder) samples -> (centerDeg, usPerDeg, encDir, encZeroRaw).

    The two poses should be less than 180 deg apart. raw = -1 means the joint has no encoder.
    """
    us_per_deg = (pulse2 - pulse1) / (angle2 - angle1)
    center_deg = angle1 + (1500 - pulse1) / us_per_deg

    if raw1 < 0:
        return center_deg, us_per_deg, 1, 0
    raw_delta = (raw2 - raw1 + 2048) % 4096 - 2048  # shortest way around, handles wrap past 4095 -> 0
    enc_dir = 1 if raw_delta / (angle2 - angle1) > 0 else -1
    enc_zero_raw = round(raw1 - enc_dir * angle1 * 4096 / 360) % 4096
    return center_deg, us_per_deg, enc_dir, enc_zero_raw


def jog(arm, joint, pulse):
    """Nudge the servo until the user says it's in place. Returns the final pulse."""
    print("Type a step in us to nudge (e.g. 20 or -50), or just press Enter when it's in place.")
    while True:
        arm.set_pulse(joint, pulse)
        step = input(f"  pulse = {pulse} us > ").strip()
        if not step:
            return pulse
        pulse += int(step)


def main():
    joint = int(sys.argv[1])
    arm = SerialArm()

    samples = []
    pulse = 1500
    for n in (1, 2):
        angle = float(input(f"Pose {n}: which joint angle will you set it to (deg)? "))
        pulse = jog(arm, joint, pulse)
        raw = arm.read_raw_encoders()[joint]
        samples += [angle, pulse, raw]

    center_deg, us_per_deg, enc_dir, enc_zero_raw = compute_calibration(*samples)
    print(f"\nJoint {joint}: centerDeg = {center_deg:.1f}f, usPerDeg = {us_per_deg:.3f}f, "
          f"encDir = {enc_dir}, encZeroRaw = {enc_zero_raw}")


if __name__ == "__main__":
    main()
