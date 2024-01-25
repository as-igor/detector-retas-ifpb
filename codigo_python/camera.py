import cv2
import subprocess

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
        path = config.get_value("path", self.id)
        self.capture.open(path, cv2.CAP_V4L2)

        if not self.capture.isOpened():
            print(f"ERROR! Unable to open camera {path}")
            return False

        # Video codec setting needed to get 1080p 30fps
        self.capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

        width = config.get_value("width", self.id)
        height = config.get_value("height", self.id)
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
            value = config.get_value(p, self.id)
            self.v4l_config(p, value)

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
        path = config.get_value("path", self.id)
        command = f"v4l2-ctl -d {path} -c {property}={value}"
        subprocess.run(command, shell=True)


class Config:
    def __init__(self):
        """
        Classe para armazenar as configurações da câmera.
        """
        self.values = {
            "path": "/dev/video0",  # Exemplo, substitua pelo caminho real da sua câmera
            "width": 640,
            "height": 480,
            # Adicione outras configurações conforme necessário
        }

    def get_value(self, key, camera_id):
        """
        Obtém o valor de uma configuração específica para uma determinada câmera.

        Parameters:
        - key (str): Chave da configuração.
        - camera_id (int): Identificador da câmera.

        Returns:
        - Valor da configuração.
        """
        return self.values.get(f"camera_{camera_id}_{key}", self.values.get(key))


# Exemplo de uso
if __name__ == "__main__":
    config = Config()

    # Inicializa e abre a câmera
    camera = Camera(0)
    if camera.open():
        # Configura as configurações da câmera
        camera.configure()

        # Lê um frame
        ret, frame = camera.read()
        if ret:
            cv2.imshow("Frame", frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            print("Erro ao ler o frame")
    else:
        print("Erro ao abrir a câmera")
