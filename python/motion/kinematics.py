"""Forward and inverse kinematics for the 5-DOF arm. Lengths in mm, angles in degrees.

Joint order everywhere: [base, shoulder, elbow, wrist_pitch, wrist_roll] (see config.py for conventions).
"""
import numpy as np

import config

L1 = config.UPPER_ARM_LENGTH
L2 = config.FOREARM_LENGTH
L3 = config.GRIPPER_LENGTH


def forward_kinematics(angles):
    """Joint angles -> grasp point (x, y, z)."""
    base, shoulder, elbow, wrist_pitch, _ = np.radians(angles)

    # Absolute angle of each link from horizontal, in the arm's vertical plane
    a1 = shoulder
    a2 = shoulder + elbow
    a3 = shoulder + elbow + wrist_pitch

    r = L1 * np.cos(a1) + L2 * np.cos(a2) + L3 * np.cos(a3)  # horizontal distance from base axis
    h = L1 * np.sin(a1) + L2 * np.sin(a2) + L3 * np.sin(a3)  # height above shoulder axis

    x = r * np.cos(base)
    y = r * np.sin(base)
    z = config.BASE_HEIGHT + h
    return float(x), float(y), float(z)


def inverse_kinematics(x, y, z, pitch=None, roll=0.0):
    """Grasp point (x, y, z) -> joint angles.

    pitch: gripper angle from horizontal (-90 = pointing straight down). If None, use -90 when
        possible, otherwise tilt in 5 degree steps up to config.FLATTEST_PITCH.
    roll: passed straight through to wrist_roll.
    Raises ValueError if the target is out of reach or violates a joint limit.
    """
    if pitch is None:
        for p in range(-90, int(config.FLATTEST_PITCH) + 1, 5):
            try:
                return inverse_kinematics(x, y, z, p, roll)
            except ValueError:
                pass
        raise ValueError(f"Target ({x}, {y}, {z}) unreachable at any pitch down to {config.FLATTEST_PITCH}")

    base = np.arctan2(y, x)

    # Reduce to a 2D problem in the arm's vertical plane
    r = np.hypot(x, y)
    h = z - config.BASE_HEIGHT

    # Back off from the grasp point along the gripper to find the wrist pitch axis
    phi = np.radians(pitch)
    wr = r - L3 * np.cos(phi)
    wh = h - L3 * np.sin(phi)

    # Law of cosines on the shoulder-elbow-wrist triangle
    cos_elbow = (wr**2 + wh**2 - L1**2 - L2**2) / (2 * L1 * L2)
    if abs(cos_elbow) > 1:
        raise ValueError(f"Target ({x}, {y}, {z}) is out of reach")
    elbow = -np.arccos(cos_elbow)  # negative = elbow-up solution

    shoulder = np.arctan2(wh, wr) - np.arctan2(L2 * np.sin(elbow), L1 + L2 * np.cos(elbow))
    wrist_pitch = phi - shoulder - elbow

    angles = [float(a) for a in np.degrees([base, shoulder, elbow, wrist_pitch])] + [float(roll)]
    check_joint_limits(angles)
    return angles


def check_joint_limits(angles):
    for name, angle in zip(config.JOINT_ORDER, angles):
        low, high = config.JOINT_LIMITS[name]
        if not low <= angle <= high:
            raise ValueError(f"{name} angle {angle:.1f} outside limits ({low}, {high})")
