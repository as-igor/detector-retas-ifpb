import numpy as np
import cv2
from extra.extra import show_img
from helpers.funcoes import *

# Create a blank image with dimensions 700x350 and 3 channels (RGB)
img = np.zeros((600, 800, 3), dtype=np.uint8)


# Fill the top half of the image with white
cv2.line(img, (0, 417), (800, 317), (255, 255, 255), 15, cv2.LINE_AA)
cv2.line(img, (0, 12), (800, 300), (255, 255, 255), 9, cv2.LINE_AA)


# Display the image
show_img(img)

mask = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
mediana = cv2.medianBlur(mask, 21)
edge = cv2.Canny(mediana, 250, 230, None, 7, True)
show_img(edge)
retas = cv2.HoughLines(edge, 1, np.pi / 180., 150, None, 0, 0)
if retas is not None:
    pares = get_pares_pontos_ordenados(retas)
    for par in pares:
        cv2.line(img, par[0], par[1], (0, 0, 255), 1, cv2.LINE_AA)
        angulo = retorna_angulo_dado_par_pontos(par[0], par[1])
        k1, k2 = corrige_par_pontos_tamanho_imagem(par[0], par[1], mask.shape)
        print(f"{angulo} graus, {par[0]} - {k1}, {par[1]} - {k2}")
    k1, k2 = corrige_par_pontos_tamanho_imagem(pares[-1][0], pares[-1][1], mask.shape)
    cv2.line(img, k1, (k2[0], k1[1]), (255, 0, 255), 1, cv2.LINE_AA)
else:
    print(f"qtd retas = 0")

show_img(img)
