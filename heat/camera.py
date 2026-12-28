"""Latest square frame from a webcam index, video file or image file."""
import threading
import time

import cv2
import numpy as np


def crop_square(frame, size):
    h, w = frame.shape[:2]
    side = min(h, w)
    y, x = (h - side) // 2, (w - side) // 2
    return cv2.cvtColor(cv2.resize(frame[y:y + side, x:x + side], (size, size)), cv2.COLOR_BGR2RGB)


class Camera(threading.Thread):
    def __init__(self, source, size):
        super().__init__(daemon=True)
        self.is_file = not source.isdigit()
        self.source = source if self.is_file else int(source)
        self.size = size
        self.frame = np.full((size, size, 3), 127, np.uint8)  # grey until the first frame arrives

    def run(self):
        while True:
            # Reopening also loops a video and recovers an unplugged webcam.
            capture = cv2.VideoCapture(self.source)
            fps = capture.get(cv2.CAP_PROP_FPS)
            pause = 1 / fps if self.is_file and fps > 0 else 0  # images report no or a negative rate
            count = 0
            while True:
                ok, frame = capture.read()
                if not ok:
                    break
                self.frame = crop_square(frame, self.size)
                count += 1
                time.sleep(pause)
            capture.release()
            if self.is_file and count == 1:
                return  # a still image
            if count == 0:
                print(f"No image from source {self.source}, retrying")
                time.sleep(1)
