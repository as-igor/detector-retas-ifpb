import cv2
from camera import Camera
from config import Config
from capture import Capture
from params import camera_params, config_params, video_params

if __name__ == "__main__":
    capture_config = Config([video_params, config_params]) # instancia as configurações de captura de video
    camera_config = Config([camera_params, config_params]) # instancia as configurações da câmera
    
    captura = Capture(capture_config) # instancia o objeto responsavel pela captura
    camera = Camera(camera_config, captura) # instancia objeto da camera
    
    # usa os metodos da camera para capturar imagem
    if camera.open():
        camera.configure()

        ret, frame = camera.read()
        if ret:
            cv2.imshow("Frame", frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            print("Error reading frame")
    else:
        print("Error opening camera")
