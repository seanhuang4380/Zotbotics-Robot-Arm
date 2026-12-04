"""Smooth joint-space motion: break a move into small steps sent at CONTROL_RATE_HZ."""
import math
import time
import numpy as np
import config


def plan_trajectory(start, target):
    """List of joint-angle lists from start to target (target included, start excluded).
    All joints start and stop together; the joint with the largest move sets the duration.
    Speed follows cosine easing. 
    """
    start = np.array(start, dtype=float)
    target = np.array(target, dtype=float)

    # Cosine easing peaks at pi/2 times its average speed, so stretch the duration to keep
    # the peak under MAX_JOINT_SPEED.
    duration = np.max(np.abs(target - start)) / config.MAX_JOINT_SPEED * math.pi / 2
    steps = max(1, math.ceil(duration * config.CONTROL_RATE_HZ))

    trajectory = []
    for i in range(1, steps + 1):
        s = (1 - math.cos(math.pi * i / steps)) / 2  # goes 0 -> 1, slow at both ends
        trajectory.append((start + s * (target - start)).tolist())
    return trajectory


def execute_trajectory(arm, trajectory, gripper):
    for angles in trajectory:
        arm.move(angles, gripper)
        time.sleep(1 / config.CONTROL_RATE_HZ)


def move_to(arm, target, gripper):
    """Move smoothly from where the arm is now to target.
    Starts from the encoder readings; joints without an encoder use the last commanded angle.
    """
    measured = arm.read_angles()
    start = [last if math.isnan(m) else m for m, last in zip(measured, arm.last_angles)]
    execute_trajectory(arm, plan_trajectory(start, target), gripper)
