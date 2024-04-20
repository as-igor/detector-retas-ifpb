import cv2 as cv
import numpy as np
from helpers.constantes import *
from helpers.funcoes import *


range_linha_ref_branca = [(0,0,135), (179, 15, 255), 'linha_ref_branca']
range_linha_ref_verde = [(63,76,140), (85, 190, 225), 'linha_ref_verde']

#range_linha_ref_cor = [(lim. inferior), (lim. superior), nome]

#min max nome
lista_ranges_linha_ref = [range_linha_ref_branca, range_linha_ref_verde]

def algoritmo0(img, teste = False):

    # 1. Encontrar os pontos das retas das linhas referencia
    # 2. Converter os pontos para pontos da imagem (coordenada y)
    # 3. Encontrar o par de pontos que possui o maior y (estara mais abaixo na imagem)
    # 4. Iterar em loop por todos os demais e ver quais que são da mesma linha de ref. (não ultrapassam MAIOR_DISTANCIA_Y_ENTRE_RETAS)
    # 5. Encontrar angulos das retas
    # 5.1 Encontrar a reta com menor y (estara mais acima na imagem)
    # 5.2 Criar uma mascara com base nesta reta, acima dela, aparece, abaixo não (para objeto)
    # 6. Rodar a deteccao de reta no objeto
    # salva frame recebido
    cv.imwrite("frame_recebido_algoritmo.png", img) 

    # hsv para fazer mascara de cor
    hsv = cv.cvtColor(img, cv.COLOR_BGR2HSV)

    # matriz que recebera todas as retas em cor detectadas
    all_lines = np.zeros_like(img)

    # iterar em cada linha de referencia indicada (o padrao sao duas: branca e verde)
    for limites in lista_ranges_linha_ref:
        low, high, nome = limites # limites de cada intervalo de cor
        mask = cv.inRange(hsv, low, high) # cria mascara
        
def encontrar_retas_linha_ref_branca():
    pass