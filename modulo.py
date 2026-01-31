import cv2
import threading
from extra.extra import run
from helpers.funcoes import show_img

DOC_ENABLED = False
DOC_EVERY_N = 100

BENCH_ENABLED = False
BENCH_WARMUP = 10
BENCH_N_FRAMES = 300


class Modulo:
    def __init__(self, server) -> None:
        self.camera = server.camera
        self.server = server
    
    def start(self):
        # inicia thread para o server
        threading.Thread(target=self.server.run, daemon=True).start()

        # inicia rotina para captura de frame da camera
        self.rotina()        

    def rotina(self):
        iteracao = 1
        while True:
            self.camera_update_routine() # checa e faz updates se existirem
            res, image = self.get_camera_frame() # captura frame
            if res: # mostra o frame
                key = cv2.waitKey(10)
                if key & 0xFF == ord('q'):
                    break
                cv2.imshow("frame", image)
                # cv2.imwrite('ultimo_frame.png', image)
                # imagem_deteccao = run(image)
                # cv2.imshow("imagem_deteccao", imagem_deteccao)
                # print(30*'#')
                print(f"Iteração: {iteracao}")
                iteracao += 1
                # cv2.destroyAllWindows()

            else: # caso erro
                print("nao foi possivel capturar o frame")
            if cv2.waitKey(5) & 0xFF == ord('q'): # checa finalizacao
                break
    
    def camera_update_routine(self):
        if self.camera.check_update():
            sucesso = self.camera.execute_update()
            if sucesso:
                print(f"Update do parametro \"{sucesso}\" foi executado com sucesso!")
            else:
                print("Ocorreu um erro no update, por favor verificar")

    def get_camera_frame(self):
        if self.camera.isOpened():
            ret, image = self.camera.read()
            if ret:
                return True, image
        return False, None
