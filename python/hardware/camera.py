"""USB camera. Images are BGR numpy arrays."""
import cv2
import config


class Camera:
    def __init__(self, index=config.CAMERA_INDEX):
        self.cap = cv2.VideoCapture(index)
        if not self.cap.isOpened():
            raise RuntimeError(f"Could not open camera {index}")

    def read(self):
        # The driver buffers a few frames; drop them so the image is from now, not from before the arm moved
        for _ in range(5):
            self.cap.grab()
        ok, frame = self.cap.read()
        if not ok:
            raise RuntimeError("Camera read failed")
        return frame


class MockCamera:
    """Stand-in for Camera: always returns the same image."""

    def __init__(self, image):
        self.image = image

    def read(self):
        return self.image
