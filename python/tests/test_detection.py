import cv2
import numpy as np
from hardware.camera import MockCamera
from perception.detection import Detector, pixel_to_world

GREEN = (0, 200, 0)  # BGR


def test_finds_green_box():
    image = np.full((480, 640, 3), 128, np.uint8)  # gray background
    cv2.rectangle(image, (300, 220), (340, 260), GREEN, -1)  # filled, centered at (320, 240)

    info = Detector(MockCamera(image)).get_object_information()
    assert info["color"] == 1
    assert np.allclose(info["position"], pixel_to_world(320.5, 240.5))


def test_no_box():
    image = np.full((480, 640, 3), 128, np.uint8)
    assert Detector(MockCamera(image)).get_object_information() is None
