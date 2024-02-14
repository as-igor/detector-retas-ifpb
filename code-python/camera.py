import subprocess

class Camera:
    def __init__(self, config_instance, capture_instance):
        self.config = config_instance
        self.capture = capture_instance
        self.update_set = {
            'flag': False,
            'parameter': None,
            'value': None
        }
        

    def open(self):
        return self.capture.open()

    def configure(self):
        to_ignore = ["path"]
        for param, value in vars(self.config).items():
            if param in to_ignore:
                print(f"skipping param \"{param}\"\n")
                continue
            # if 'automatic' in param:
            #     self.execute_camera_param_change(self.config.path, param, 0)
            #     continue
            
            self.execute_camera_param_change(param, value)

    def read(self):
        return self.capture.read()
    
    def release(self):
        return self.capture.release()

    def execute_camera_param_change(self, param, value):
        command = f"sudo v4l2-ctl -d {self.config.path} -c {param}={value}"
        subprocess.run(command, shell=True)
        print(f'"{param}" set to {value}\n')
        self.update_param_value(param, value)

    def update_param_value(self, param, value):
        vars(self.config)[param] = value
    
    def get_param_value(self, param):
        return vars(self.config)[param]

    def check_update_set(self):
        if self.update_set['flag']:
            self.execute_camera_param_change(self.update_set['parameter'], self.update_set['value'])
            self.update_set['flag'] = False
