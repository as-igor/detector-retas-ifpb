import subprocess
import json
from config import Config
from capture import Capture
from algoritmo import Algoritmo
from helpers.constantes import PATH_ULTIMA_CONFIGURACAO_PARAMETROS_CAMERA
class Camera:
    def __init__(self, config_instance : Config, capture_instance : Capture, algoritmo : Algoritmo):
        self.config = config_instance
        self.capture = capture_instance
        self.has_update = False
        self.update_info = {
            'parameter': None,
            'value': None
        }
        self.algoritmo = algoritmo
        
    # Camera capture video methods
    def open(self):
        return self.capture.open()

    def isOpened(self):
        return self.capture.isOpened()

    def configure(self):
        to_ignore = ["path"]
        for param, value in vars(self.config).items():
            if param in to_ignore:
                print(f"skipping param \"{param}\"\n")
                continue
            self.change_param(param, value)

    def read(self):
        return self.capture.read()
    
    def release(self):
        return self.capture.release()

    # Camera update settings methods
    def get_param_value(self, param):
        return vars(self.config)[param]
    
    def change_param(self, param, value):
        try:
            self.run_change_shell_process(param, value)
        except Exception as e:
            print(f"Error setting \"{param}\" to {value}\nErro: {e}")
            return False
        print(f'"{param}" set to {value}\n')
        self.update_param_value(param, value)
        return param

    def run_change_shell_process(self, param, value):
        command = f"sudo v4l2-ctl -d {self.config.path} -c {param}={value}"
        try:
            subprocess.run(command, shell=True)
        except Exception as e:
            raise e

    def update_param_value(self, param, value):
        vars(self.config)[param] = value
        self.escreve_parametros_arquivo()
    
    def check_update(self):
        return self.has_update

    def execute_update(self):
        param, value = self.update_info['parameter'], self.update_info['value']
        sucesso = self.change_param(param, value)
        self.has_update = False
        return sucesso
    
    def escreve_parametros_arquivo(self):
        with open(PATH_ULTIMA_CONFIGURACAO_PARAMETROS_CAMERA, 'w') as file:
            json.dump(vars(self.config), file, indent=2)