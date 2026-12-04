"""Sorting loop: look for a box, pick it up, drop it over the bin for its color, repeat.
"""
import time

import config
from hardware.arm import SerialArm
from hardware.camera import Camera
from motion.kinematics import inverse_kinematics
from motion.trajectory import move_to
from perception.detection import Detector

POLL_INTERVAL = 0.5  # s between pictures when there's nothing to sort


def set_gripper(arm, gripper):
    arm.move(arm.last_angles, gripper)
    time.sleep(config.GRIPPER_WAIT)


def pick_and_place(arm, box_position, drop_position):
    # Solve every pose first, so an unreachable target is caught before the arm moves at all
    x, y, z = box_position
    above_box = inverse_kinematics(x, y, z + config.APPROACH_HEIGHT)
    at_box = inverse_kinematics(x, y, z)
    over_bin = inverse_kinematics(*drop_position)

    move_to(arm, above_box, config.GRIPPER_OPEN)
    move_to(arm, at_box, config.GRIPPER_OPEN)
    set_gripper(arm, config.GRIPPER_CLOSED)
    move_to(arm, above_box, config.GRIPPER_CLOSED)
    move_to(arm, config.LOOK_ANGLES, config.GRIPPER_CLOSED)  # raised safe pose between pick and drop
    move_to(arm, over_bin, config.GRIPPER_CLOSED)
    set_gripper(arm, config.GRIPPER_OPEN)
    move_to(arm, config.LOOK_ANGLES, config.GRIPPER_OPEN)  # ready for the next picture


def sort_one(arm, detector):
    """Arm must be at LOOK_ANGLES. Detect one box and sort it; returns True if a box was sorted."""
    info = detector.get_object_information()
    if info is None:
        return False

    drop_position = config.BIN_POSITIONS.get(info["color"])
    if drop_position is None:
        print(f"Skipping box: no bin for color {info['color']}")
        return False

    try:
        pick_and_place(arm, info["position"], drop_position)
    except ValueError as e:  # from IK: out of reach or past a joint limit
        print(f"Skipping box at {info['position']}: {e}")
        return False

    print(f"Sorted color {info['color']} box from {info['position']}")
    return True


def main():
    arm = SerialArm()
    detector = Detector(Camera())

    move_to(arm, config.LOOK_ANGLES, config.GRIPPER_OPEN)
    while True:
        if not sort_one(arm, detector):
            time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    main()
