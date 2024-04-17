import cv2
import threading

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
        while True:
            self.camera_update_routine() # checa e faz updates se existirem
            res, image = self.get_camera_frame() # captura frame
            if res: # mostra o frame
                cv2.imshow("frame", image)
                cv2.imwrite('ultimo_fram.png', image)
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
