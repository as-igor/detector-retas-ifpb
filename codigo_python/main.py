import cv2
from camera import Camera
from config import Config
from capture import Capture
from params.camera import camera_params
from params.paths import path_params
from params.video import video_params


if __name__ == "__main__":
    capture_config = Config([video_params, path_params]) # instancia as configurações de captura de video
    camera_config = Config([camera_params, path_params]) # instancia as configurações da câmera
    
    captura = Capture(capture_config) # instancia o objeto responsavel pela captura
    camera = Camera(camera_config, captura) # instancia objeto da camera
    
    # usa os metodos da camera para capturar imagem
    if camera.open():
        camera.configure()
        cv2.namedWindow("Camera Feed", cv2.WINDOW_NORMAL)
        while True:
            ret, frame = camera.read()
            # Check if the frame was successfully read
            if not ret:
                print("Error: Could not read frame.")
                break
            cv2.imshow("Camera Feed", frame)
            # Check for the 'q' key to exit the loop and close the window
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        camera.release()
        cv2.destroyAllWindows()
    else:
        print("Error opening camera")
