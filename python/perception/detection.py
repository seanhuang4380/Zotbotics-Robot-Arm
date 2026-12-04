"""Find a colored box in a camera image and work out where it is on the table.
Classification is color thresholding; change find_box() to implement ML
Positions are only valid for images taken with the arm at config.LOOK_ANGLES.
"""
import cv2
import numpy as np

import config

# Maps pixel (u, v) -> table (x, y) in mm, built from the 4 calibration points
PIXEL_TO_TABLE = cv2.getPerspectiveTransform(
    np.array(config.CAMERA_PIXEL_POINTS, np.float32), np.array(config.CAMERA_TABLE_POINTS, np.float32)
)


def find_box(image):
    """BGR image -> (color label, (u, v) pixel center) of the largest colored box, or None."""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    best = None  # (area, color, center)

    for color, ranges in enumerate(config.COLOR_RANGES):
        mask = np.zeros(hsv.shape[:2], np.uint8)
        for low, high in ranges:
            mask = cv2.bitwise_or(mask, cv2.inRange(hsv, np.array(low, np.uint8), np.array(high, np.uint8)))

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            area = cv2.contourArea(contour)
            if area >= config.MIN_BOX_AREA and (best is None or area > best[0]):
                x, y, w, h = cv2.boundingRect(contour)
                best = (area, color, (x + w / 2, y + h / 2))

    if best is None:
        return None
    return best[1], best[2]


def pixel_to_world(u, v):
    """Pixel center of a box -> its grasp point (x, y, z) in mm."""
    x, y = cv2.perspectiveTransform(np.array([[[u, v]]], np.float32), PIXEL_TO_TABLE)[0][0]
    return float(x), float(y), config.BOX_GRASP_HEIGHT


class Detector:
    def __init__(self, camera):
        self.camera = camera

    def get_object_information(self):
        """Take a picture -> {"color": int, "position": (x, y, z)}, or None if no box is seen."""
        found = find_box(self.camera.read())
        if found is None:
            return None
        color, (u, v) = found
        return {"color": color, "position": pixel_to_world(u, v)}


if __name__ == "__main__":
    from hardware.camera import Camera
    print(find_box(Camera().read()))
