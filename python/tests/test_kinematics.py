import numpy as np
import pytest

import config
from motion.kinematics import forward_kinematics, inverse_kinematics


def test_fk_straight_out():
    total = config.UPPER_ARM_LENGTH + config.FOREARM_LENGTH + config.GRIPPER_LENGTH
    assert np.allclose(forward_kinematics([0, 0, 0, 0, 0]), (total, 0, config.BASE_HEIGHT))


@pytest.mark.parametrize("target", [
    (250, 0, 50),
    (200, 100, 0),
    (150, -150, 80),
    (260, 50, 100),
])
def test_ik_fk_round_trip(target):
    angles = inverse_kinematics(*target)
    assert np.allclose(forward_kinematics(angles), target, atol=0.01)


def gripper_pitch(angles):
    return angles[1] + angles[2] + angles[3]


def test_near_target_points_straight_down():
    assert np.isclose(gripper_pitch(inverse_kinematics(200, 0, 0)), -90)


def test_far_target_tilts_gripper():
    target = (340, 0, 0)  # beyond straight-down reach
    angles = inverse_kinematics(*target)
    assert -90 < gripper_pitch(angles) <= config.FLATTEST_PITCH
    assert np.allclose(forward_kinematics(angles), target, atol=0.01)


def test_unreachable_raises():
    with pytest.raises(ValueError):
        inverse_kinematics(1000, 0, 0)
