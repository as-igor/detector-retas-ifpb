import sys
import cv2
import numpy as np
from helpers.funcoes import *
from helpers.algoritmo0 import *

def detecta_pares_pontos_retas_linha_ref1(imagem_tons_de_cinza : cv2.typing.MatLike, nome : str, teste : bool = False):
    # aplica embacamento na imagem 
    imagem_embacada = cv2.blur(imagem_tons_de_cinza, (7, 7))
    mostrar_imagem(f"pos embacamento {nome}", imagem_embacada, teste)

    # # aplica threshold
    val, imagem_binaria_threshold = cv2.threshold(imagem_embacada, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    mostrar_imagem(f"pos threshhold {nome}", imagem_binaria_threshold, teste)
    # if teste:
    #     print(f"valor threshhold = {val}")

    # operacoes de fechamento e abertura para polir a imagem, variar de acordo
    # imagem_pos_fechamento = cv2.morphologyEx(imagem_embacada, cv2.MORPH_CLOSE, kernel, iterations=20)
    # mostrar_imagem(f"pos operacao fechamento {nome}", imagem_pos_fechamento, teste)
    kernel = cv2.getStructuringElement(cv2.MORPH_CROSS,(3, 3))
    imagem_pos_dilatacao = cv2.dilate(imagem_binaria_threshold, kernel, iterations=1)
    mostrar_imagem(f"pos dilatacao {nome}", imagem_pos_dilatacao, teste)
    # imagem_pos_abertura = cv2.morphologyEx(imagem_pos_fechamento, cv2.MORPH_OPEN, kernel, iterations=10)
    # mostrar_imagem(f"pos operacao abertura {nome}", imagem_pos_abertura, teste)

    # aplica deteccao de borda canny 
    imagem_pos_canny = cv2.Canny(imagem_pos_dilatacao, 50, 250, apertureSize=3)
    mostrar_imagem(f"pos filtro canny {nome}", imagem_pos_canny, teste)

    # hough transform para detectar retas
    raw_pares_rho_theta = cv2.HoughLines(imagem_pos_canny, .5, np.pi/180., 350)
 
    if raw_pares_rho_theta is None:
        return None
    
    print(f"Qtd. retas detectadas para range ({nome}) = {len(raw_pares_rho_theta)}")
    return get_pares_pontos_ordenados(raw_pares_rho_theta)


def detecta_pares_pontos_retas_linha_ref2(imagem_tons_de_cinza : cv2.typing.MatLike, nome : str, teste : bool = False):
    # aplica embacamento na imagem 
    imagem_embacada = cv2.GaussianBlur(imagem_tons_de_cinza, (5,5), 0)
    mostrar_imagem(f"pos embacamento {nome}", imagem_embacada, teste)

    # # aplica threshold
    val, imagem_binaria_threshold = cv2.threshold(imagem_embacada, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    mostrar_imagem(f"pos threshhold {nome}", imagem_binaria_threshold, teste)
    # if teste:
    #     print(f"valor threshhold = {val}")

    # operacoes de fechamento e abertura para polir a imagem, variar de acordo
    # imagem_pos_fechamento = cv2.morphologyEx(imagem_embacada, cv2.MORPH_CLOSE, kernel, iterations=20)
    # mostrar_imagem(f"pos operacao fechamento {nome}", imagem_pos_fechamento, teste)
    kernel = cv2.getStructuringElement(cv2.MORPH_CROSS,(3, 3))
    imagem_pos_dilatacao = cv2.dilate(imagem_binaria_threshold, kernel, iterations=1)
    mostrar_imagem(f"pos dilatacao {nome}", imagem_pos_dilatacao, teste)
    # imagem_pos_abertura = cv2.morphologyEx(imagem_pos_fechamento, cv2.MORPH_OPEN, kernel, iterations=10)
    # mostrar_imagem(f"pos operacao abertura {nome}", imagem_pos_abertura, teste)

    # aplica deteccao de borda canny 
    imagem_pos_canny = cv2.Canny(imagem_pos_dilatacao, 50, 250, apertureSize=3)
    mostrar_imagem(f"pos filtro canny {nome}", imagem_pos_canny, teste)

    # hough transform para detectar retas
    raw_pares_rho_theta = cv2.HoughLines(imagem_pos_canny, .5, np.pi/180., 350)
 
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
        imagem_colorida = cv2.imread(el, cv2.IMREAD_COLOR)
        res = detecta_pares_pontos_retas_linha_ref(image, 'linha ref. verde', True)
        print(f"res = {res}")
        if res is None:
            print('Nao foram detectadas retas')
        else:
            for par in res:
                pt1, pt2 = par
                cv2.line(imagem_colorida, pt1, pt2, (0,0,255), 1, cv2.LINE_AA)
                print(f"angulo = {retorna_angulo_dado_par_pontos(pt1, pt2)}")
        cv2.namedWindow(f'window for {el}', cv2.WINDOW_KEEPRATIO)
        while True:
            cv2.imshow(f'window for {el}', imagem_colorida)
            cv2.resizeWindow(f'window for {el}', 500, 500)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

if __name__ == "__main__":
    main()
