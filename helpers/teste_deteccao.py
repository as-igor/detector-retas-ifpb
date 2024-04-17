import sys
import cv2
import numpy as np
from funcoes import *

def detecta_pares_pontos_retas_linha_ref1(imagem_tons_de_cinza : cv2.typing.MatLike, nome : str, teste : bool = False):
    # aplica embacamento na imagem 
    imagem_embacada = cv2.blur(imagem_tons_de_cinza, (7, 7))
    mostrar_imagem(f"pos embacamento {nome}", imagem_embacada, teste)

    # # aplica threshold
    # val, imagem_binaria_threshold = cv2.threshold(imagem_embacada, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    # mostrar_imagem(f"pos threshhold {nome}", imagem_binaria_threshold, teste)
    # if teste:
    #     print(f"valor threshhold = {val}")

    # operacoes de fechamento e abertura para polir a imagem, variar de acordo
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT,(5,5))
    imagem_pos_fechamento = cv2.morphologyEx(imagem_embacada, cv2.MORPH_CLOSE, kernel, iterations=20)
    mostrar_imagem(f"pos operacao fechamento {nome}", imagem_pos_fechamento, teste)
    
    # imagem_pos_abertura = cv2.morphologyEx(imagem_pos_fechamento, cv2.MORPH_OPEN, kernel, iterations=10)
    # mostrar_imagem(f"pos operacao abertura {nome}", imagem_pos_abertura, teste)

    # aplica deteccao de borda canny 
    imagem_pos_canny = cv2.Canny(imagem_pos_fechamento, 150, 450, apertureSize=3)
    mostrar_imagem(f"pos filtro canny {nome}", imagem_pos_canny, teste)

    # hough transform para detectar retas
    raw_pares_rho_theta = cv2.HoughLines(imagem_pos_canny, .5, np.pi/180., 200)
 
    if raw_pares_rho_theta is None:
        return None
    
    print(f"Qtd. retas detectadas para range ({nome}) = {len(raw_pares_rho_theta)}")
    return get_pares_pontos_ordenados(raw_pares_rho_theta)

def main():
    # The first element of sys.argv is the script name itself
    script_name = sys.argv[0]
    print("Script name:", script_name)
    
    # The rest of the elements are the command-line arguments
    arguments = sys.argv[1:]
    print("Arguments:", arguments)

    for el in arguments:
        image = cv2.imread(el, cv2.IMREAD_GRAYSCALE)
        res = detecta_pares_pontos_retas_linha_ref1(image, 'linha ref. branca', True)
        print(f"res = {res}")
        if res is None:
            print('Nao foram detectadas retas')
            continue
        for num, par in enumerate(res):
            pt1, pt2 = par
            cv2.line(image, pt1, pt2, (0,0,255), 1, cv2.LINE_AA)
        while True:
            cv2.imshow(f"retas", image)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break



if __name__ == "__main__":
    main()
