import cv2
import subprocess
from config import Config

class Camera:
    def __init__(self, camera_id, config_instance):
        self.id = camera_id
        self.config_base = f"camera_{camera_id}_"
        self.capture = cv2.VideoCapture()
        self.config = config_instance

    def open(self):
        path = self.config.get_property_name("path", self.id)
        self.capture.open(path, cv2.CAP_V4L2)

        if not self.capture.isOpened():
            print(f"ERROR! Unable to open camera {path}")
            return False

        self.capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

        width = self.config.get_property_name("width", self.id)
        height = self.config.get_property_name("height", self.id)
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

        return True

    def configure(self):
        params = [
            "brightness",
            "contrast",
            "exposure_absolute",
            "focus_absolute",
            "white_balance_temperature",
            "gain",
        ]

        self.v4l_config("exposure_auto_priority", 0)
        self.v4l_config("exposure_auto", 1)
        self.v4l_config("focus_auto", 0)
        self.v4l_config("white_balance_temperature_auto", 0)

        for p in params:
            value = self.config.get_property_name(p, self.id)
            self.v4l_config(p, value)

    def read(self):
        ret, frame = self.capture.read()
        return ret, frame

    def v4l_config(self, property, value):
        path = self.config.get_property_name("path", self.id)
        command = f"v4l2-ctl -d {path} -c {property}={value}"
        subprocess.run(command, shell=True)
