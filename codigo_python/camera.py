import cv2
import subprocess
from typing import List

class Camera:
    def __init__(self, camera_id):
        """
        Classe para manipular uma câmera usando OpenCV.

        Parameters:
        - camera_id (int): Identificador da câmera.
        """
        self.id = camera_id
        self.config_base = f"camera_{camera_id}_"
        self.capture = cv2.VideoCapture()

    def open(self):
        """
        Abre a câmera.

        Returns:
        - bool: True se a câmera foi aberta com sucesso, False caso contrário.
        """
        path = config.values[self.config_base]["path"]
        self.capture.open(path, cv2.CAP_V4L2)

        if not self.capture.isOpened():
            print(f"ERROR! Unable to open camera {path}")
            return False

        # Video codec setting needed to get 1080p 30fps
        self.capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

        width = config.values["width"]
        height = config.values["height"]
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

        return True

    def configure(self):
        """
        Configura as propriedades da câmera usando o utilitário v4l2-ctl.
        """
        params = [
            "brightness",
            "contrast",
            "exposure_absolute",
            "focus_absolute",
            "white_balance_temperature",
            "gain",
        ]

        # Common settings
        self.v4l_config("exposure_auto_priority", 0)
        self.v4l_config("exposure_auto", 1)  # Manual mode
        self.v4l_config("focus_auto", 0)
        self.v4l_config("white_balance_temperature_auto", 0)

        for p in params:
            self.v4l_config(p, config.values[self.config_base][p])

    def read(self):
        """
        Lê um frame da câmera.

        Returns:
        - Tuple[bool, np.ndarray]: Um par (sucesso, frame). Sucesso é True se a leitura foi bem-sucedida.
        """
        ret, frame = self.capture.read()
        return ret, frame

    def v4l_config(self, property, value):
        """
        Configura uma propriedade da câmera usando v4l2-ctl.

        Parameters:
        - property (str): Nome da propriedade.
        - value: Valor da propriedade.
        """
        path = config.values[self.config_base]["path"]
        command = f"v4l2-ctl -d {path} -c {property}={value}"
        subprocess.run(command, shell=True)


class Config:
    def __init__(self):
        """
        Classe para armazenar as configurações da câmera.
        """
        # Assuming config_base_ is equivalent to "camera__"
        self.values = {
            "camera_0_brightness": 50,
            "camera_0_contrast": 50,
            "camera_0_exposure_absolute": 100,
            "camera_0_focus_absolute": 0,
            "camera_0_white_balance_temperature": 4000,
            "camera_0_gain": 0,
            "width": 640,
            "height": 480,
        }


# Example usage
if __name__ == "__main__":
    config = Config()

    # Initialize and open camera
    camera = Camera(0)
    if camera.open():
        # Configure camera settings
        camera.configure()

        # Read a frame
        ret, frame = camera.read()
        if ret:
            cv2.imshow("Frame", frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            print("Error reading frame")
    else:
        print("Error opening camera")
