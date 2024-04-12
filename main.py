from camera import Camera
from config import Config
from capture import Capture
from algoritmo import Algoritmo
from server import Server
from modulo import Modulo
from params.camera import camera_params
from params.paths import path_params
from params.video import video_params

def instantiate_server(camera):
    server = Server(camera)
    return server

def instantiate_camera_module():
    capture_config = Config([video_params, path_params]) # instancia as configurações de captura de video
    camera_config = Config([camera_params, path_params]) # instancia as configurações da câmera
    algoritmo = Algoritmo() # instancia objeto com algoritmo a ser executado
    
    captura = Capture(capture_config) # instancia o objeto responsavel pela captura
    camera = Camera(camera_config, captura, algoritmo) # instancia objeto da camera
    
    # usa os metodos da camera para capturar imagem
    try:
        camera.open()
    except Exception as e:
        print(f"Erro ao abrir / configurar camera: {e}")
        raise e

    # configura a camera para os parametros setados em params/camera
    camera.configure()

    # retorna um instancia totalmente configurada e pronta para uso
    return camera

if __name__ == "__main__":
    # instancia objeto da camera
    camera = instantiate_camera_module()

    # instancia objeto do servidor (precisa do objeto câmera)
    server = instantiate_server()

    # instancia um objeto do modulo da camera
    modulo = Modulo(camera, server)
    
    # inicia o modulo (thread para o server e while true na rotina da camera)
    modulo.start()

    # encerra o programa
    exit(0)