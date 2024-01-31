import subprocess

class Camera:
    def __init__(self, config_instance, capture_instance):
        self.config = config_instance
        self.capture = capture_instance

    def open(self):
        return self.capture.open()

    def configure(self):
        to_ignore = ["path"]
        for property, value in vars(self.config).items():
            if property in to_ignore:
                print(f"skipping property \"{property}\"\n")
                continue
            # if 'automatic' in property:
            #     self.execute_camera_property_change(self.config.path, property, 0)
            #     continue
            
            self.execute_camera_property_change(self.config.path, property, value)

    def read(self):
        return self.capture.read()
    
    def release(self):
        return self.capture.release()

    def execute_camera_property_change(self, path, property, value):
        command = f"sudo v4l2-ctl -d {path} -c {property}={value}"
        subprocess.run(command, shell=True)
        print(f'"{property}" set to {value}\n')
        self.update_param_value(property, value)

    def update_param_value(self, param, value):
        vars(self.config)[param] = value
    
    def get_param_value(self, param):
        return vars(self.config)[param]
