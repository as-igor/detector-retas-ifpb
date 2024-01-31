import cv2
import time
import threading
from camera import Camera
from config import Config
from capture import Capture
from params.camera import camera_params
from params.paths import path_params
from params.video import video_params


PARAMS = [
    'focus_absolute',
    'exposure_time_absolute'
    'focus_absolute'
    'sharpness'
    'white_balance_temperature'
    'gain'
    'saturation'
    'contrast'
    'brightness'
]
param_idx = 0

def adjust_param(camera):
    while not exit_flag[param_idx]:
        prop_name = PARAMS[param_idx]
        camera.execute_camera_property_change(camera.config.path, prop_name, camera.get_param_value(prop_name) + 5)
        #executar algoritmo aqui
        time.sleep(.5)


if __name__ == "__main__":

    exit_flag = [False] * len(PARAMS)
                 
    capture_config = Config([video_params, path_params]) # instancia as configurações de captura de video
    camera_config = Config([camera_params, path_params]) # instancia as configurações da câmera
    
    captura = Capture(capture_config) # instancia o objeto responsavel pela captura
    camera = Camera(camera_config, captura) # instancia objeto da camera
    
    # usa os metodos da camera para capturar imagem
    if camera.open():
        camera.configure()
        cv2.namedWindow("Camera Feed", cv2.WINDOW_NORMAL)

        # Start a separate thread to adjust param continuously
        param_thread = threading.Thread(target=adjust_param, args=(camera,))
        param_thread.start()

        while True:
            ret, frame = camera.read()
            # Check if the frame was successfully read
            if not ret:
                print("Error: Could not read frame.")
                break
            cv2.imshow("Camera Feed", frame)
            # Check for the 'q' key to exit the loop and close the window
            if cv2.waitKey(1) & 0xFF == ord('q'):
                exit_flag[param_idx] = True  # Set the exit flag to stop the param adjustment thread
                break
            if cv2.waitKey(1) & 0xFF == ord('s'):
                exit_flag[param_idx] = True  # Set the exit flag to stop the param adjustment thread
                param_idx += 1
    else:
        print("Error opening camera")
    
    camera.release()
    cv2.destroyAllWindows()
