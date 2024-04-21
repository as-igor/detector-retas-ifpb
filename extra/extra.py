import cv2
import numpy as np
from helpers.funcoes import *
from helpers.algoritmo0 import *

range_linha_ref_branca = [(0,0,135), (179, 15, 255), 'linha_ref_branca']
range_linha_ref_verde = [(90,164,255), (90, 202, 255), 'linha_ref_verde']

#range_linha_ref_cor = [(lim. inferior), (lim. superior), nome]

#min max nome
lista_ranges_linha_ref = [range_linha_ref_branca]

def run():
    img = cv2.imread('ultimo_fram.png', cv2.IMREAD_COLOR)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    for elemento in lista_ranges_linha_ref:
        low, high, nome = elemento
        mask = cv2.inRange(hsv, low, high)
        mediana = cv2.medianBlur(mask, 21)
        edge = cv2.Canny(mediana, 250, 230, None, 7, True)
        show_img(edge)
        retas = cv2.HoughLines(edge, 1, np.pi / 180., 150, None, 0, 0)
        if retas is not None:
            print(f"qtd retas para {nome} = {len(retas)}")
            pares = get_pares_pontos_ordenados(retas)
            for par in pares:
                if nome == "linha_ref_branca":
                    cv2.line(img, par[0], par[1], (0, 0, 255), 1, cv2.LINE_AA)
                else:
                    cv2.line(img, par[0], par[1], (255, 0, 0), 1, cv2.LINE_AA)
                angulo = retorna_angulo_dado_par_pontos(par[0], par[1])
                k1, k2 = corrige_par_pontos_tamanho_imagem(par[0], par[1], mask.shape)
                print(f"{angulo} graus, {k1},{k2}")
                m, c = dados_reta(k1, k2)
                print(f"m={m}, c={c}")
        else:
            print(f"qtd retas para {nome} = 0")
    cv2.line(img, (0, 423), (799, 431), (255, 0, 255), 1, cv2.LINE_AA)
    show_img(img)

if __name__ == "__main__":
    # run()
    img = cv2.imread('ultimo_fram.png', cv2.IMREAD_COLOR)
    algoritmo0(img)