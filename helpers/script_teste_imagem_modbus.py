from algoritmo0 import algoritmo0 as deteccao_retas, COD_NAO_ENCONTROU_RETAS_REF, COD_NAO_ENCONTROU_RETAS_OBJ
from cliente_leitura_modbus import escrita_leitura_modbus
import cv2

if __name__ == "__main__":
    # initialize the camera, for multiple camera connected with assign a value in cam_port
    CAM_PORT = -1
    cam = cv2.VideoCapture(CAM_PORT)
    result, img = cam.read()
    if not result:
        print('Erro ao fazer leitura de frame da camera')
    angulo = deteccao_retas(img, True)
    
    if angulo == COD_NAO_ENCONTROU_RETAS_REF:
        print('reta de referencia nao encontrada')
    elif angulo == COD_NAO_ENCONTROU_RETAS_OBJ:
        print('reta do objeto nao encontrada')
    else:
        print(f"angulo obtido = {angulo}")
    
    escrita_leitura_modbus(11, int(angulo * 100))
