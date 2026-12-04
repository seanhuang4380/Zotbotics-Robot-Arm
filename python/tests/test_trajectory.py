import numpy as np
import config
from hardware.arm import MockArm
from motion.trajectory import move_to, plan_trajectory

START = [0, 90, -90, -90, 0]
TARGET = [45, 60, -120, -60, 30]


def test_ends_exactly_at_target():
    assert np.allclose(plan_trajectory(START, TARGET)[-1], TARGET)


def test_respects_max_speed():
    points = np.array([START] + plan_trajectory(START, TARGET))
    max_step = config.MAX_JOINT_SPEED / config.CONTROL_RATE_HZ
    assert np.all(np.abs(np.diff(points, axis=0)) <= max_step + 1e-9)


def test_move_to_mock_arm():
    arm = MockArm()
    move_to(arm, TARGET, config.GRIPPER_CLOSED)
    assert np.allclose(arm.read_angles(), TARGET)
    assert arm.gripper == config.GRIPPER_CLOSED
