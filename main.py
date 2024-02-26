import cv2
import time
import threading
from camera import Camera
from config import Config
from capture import Capture
from algoritmo import Algoritmo
from params.camera import camera_params
from params.paths import path_params
from params.video import video_params
from server import Server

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

def instantiate_and_run_server(camera, algoritmo):
    server = Server(camera, algoritmo)
    server.run()

def instantiate_camera_module():
    capture_config = Config([video_params, path_params]) # instancia as configurações de captura de video
    camera_config = Config([camera_params, path_params]) # instancia as configurações da câmera
    
    captura = Capture(capture_config) # instancia o objeto responsavel pela captura
    camera = Camera(camera_config, captura) # instancia objeto da camera
    algoritmo = Algoritmo() # instancia objeto com algoritmo a ser executado
    
    # usa os metodos da camera para capturar imagem
    try:
        camera.open()
    except Exception as e:
        print(f"Erro ao abrir / configurar camera: {e}")
        raise e

    camera.configure()
    # start a separate thread to adjust param continuously
    param_thread = threading.Thread(target=instantiate_and_run_server, args=(camera, algoritmo))
    param_thread.start()
    camera.release()
    return camera
    if camera.open():
        camera.configure()
        # cv2.namedWindow("Camera", cv2.WINDOW_NORMAL)

        # Start a separate thread to adjust param continuously
        param_thread = threading.Thread(target=instantiate_and_run_server, args=(camera, algoritmo))
        param_thread.start()

        while True:
            if camera.check_update():
                sucesso = camera.execute_update()
                if sucesso:
                    print(f"Update do parametro \"{sucesso}\" foi executado com sucesso!")
                else:
                    print("Ocorreu um erro no update, por favor verificar")
            # ret, frame = camera.read()
            # # Check if the frame was successfully read
            # if not ret:
            #     print("Error: Could not read frame.")
            #     break
            # cv2.imshow("Camera", frame)
            # # Check for the 'q' key to exit the loop and close the window
            # if cv2.waitKey(1) & 0xFF == ord('q'):
            #     break
    else:
        print("Error opening camera")
    
    camera.release()
    cv2.destroyAllWindows()
