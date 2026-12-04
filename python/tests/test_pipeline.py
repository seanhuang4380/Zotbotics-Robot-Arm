import time
import numpy as np
import config
from hardware.arm import MockArm
from main import sort_one


class FakeDetector:
    def __init__(self, info):
        self.info = info

    def get_object_information(self):
        return self.info


def test_sorts_box_and_returns_to_look_pose(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda s: None)
    arm = MockArm()
    assert sort_one(arm, FakeDetector({"color": 1, "position": (200.0, 0.0, 30.0)}))
    assert np.allclose(arm.last_angles, config.LOOK_ANGLES)
    assert arm.gripper == config.GRIPPER_OPEN


def test_unreachable_box_skipped():
    arm = MockArm()
    assert not sort_one(arm, FakeDetector({"color": 1, "position": (1000.0, 0.0, 30.0)}))
    assert arm.last_angles == list(config.HOME_ANGLES)  # never moved
