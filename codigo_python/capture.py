import cv2

import cv2

class Capture(cv2.VideoCapture):
    def __init__(self, config_instance):
        super().__init__()
        self.config = config_instance

    def open(self):
        super().open(self.config.path, cv2.CAP_V4L2)

        if not self.isOpened():
            print(f"ERROR! Unable to open camera {self.config.path}")
            return False

        self.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.width)
        self.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.height)
        self.set(cv2.CAP_PROP_FPS, self.config.fps)
        return True


