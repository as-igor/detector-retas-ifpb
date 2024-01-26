import cv2

class Capture:
    def __init__(self, config_instance):
        self.capture = cv2.VideoCapture()
        self.config = config_instance

    def open(self):
        self.capture.open(self.config.path, cv2.CAP_V4L2)

        if not self.capture.isOpened():
            print(f"ERROR! Unable to open camera {self.config.path}")
            return False

        self.capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.height)
        self.capture.set(cv2.CAP_PROP_FPS, self.config.fps)
        return True

    def read(self):
        ret, frame = self.capture.read()
        return ret, frame

