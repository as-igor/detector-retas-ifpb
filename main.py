import cv2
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
    param_thread = threading.Thread(target=instantiate_and_run_server, args=(camera, algoritmo), daemon=True)
    param_thread.start()
    return camera

def get_camera_frame(camera):
    if camera.isOpened():
        ret, image = camera.read()
        if ret:
            return True, image
    return False, None

def camera_update_routine(camera):
    if camera.check_update():
        sucesso = camera.execute_update()
        if sucesso:
            print(f"Update do parametro \"{sucesso}\" foi executado com sucesso!")
        else:
            print("Ocorreu um erro no update, por favor verificar")

if __name__ == "__main__":
    camera = instantiate_camera_module()
    while True:
        camera_update_routine(camera)
        res, image = get_camera_frame(camera)
        if res:
            cv2.imshow("frame", image)
        else:
            print("nao foi possivel capturar o frame")
        if cv2.waitKey(5) & 0xFF == ord('q'):
            break
    exit(0)
    