import subprocess
from capture import Capture

class Camera:
    def __init__(self, config_instance, capture_instance):
        self.config = config_instance
        self.capture = capture_instance

    def open(self):
        return self.capture.open()

    def configure(self):
        self.execute_camera_property_change(self.config.path, "exposure_auto_priority", 0)
        self.execute_camera_property_change(self.config.path, "exposure_auto", 1)
        self.execute_camera_property_change(self.config.path, "focus_auto", 0)
        self.execute_camera_property_change(self.config.path, "white_balance_temperature_auto", 0)

        to_ignore = ["path"]
        for property, value in vars(self.config).items():
            if property in to_ignore:
                print(f"skipping {property}")
                continue
            self.execute_camera_property_change(self.config.path, property, value)

    def read(self):
        return self.capture.read()
    
    def release(self):
        return self.capture.release()

    def execute_camera_property_change(self, path, property, value):
        command = f"v4l2-ctl -d {path} -c {property}={value}"
        subprocess.run(command, shell=True)
        print(f'{property} setada para {value}')
