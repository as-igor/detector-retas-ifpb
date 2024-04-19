import cv2 as cv
import numpy as np
from helpers.constantes import *
from helpers.funcoes import *

# Definindo as variáveis de cores para marcar as retas na imagem
blue = (0, 0, 255)
red = (255, 0, 0)
green = (0, 255, 0)
magenta = (255, 0, 255)
cyan = (0, 255, 255)
yellow = (255, 255, 0)

# Lista 'colors'
colors = [blue, red, green, magenta, cyan, yellow]

range_linha_ref_branca = [(0,0,135), (179, 15, 255), 'linha_ref_branca']
range_linha_ref_verde = [(63,76,140), (85, 190, 225), 'linha_ref_verde']

#range_linha_ref_cor = [(lim. inferior), (lim. superior), nome]

#min max nome
lista_ranges_linha_ref = [range_linha_ref_branca, range_linha_ref_verde]
    
def detecta_pares_pontos_retas_objeto(imagem_tons_de_cinza : cv.typing.MatLike, teste : bool = False):
    # aplica embacamento na imagem
    img_embacada = cv.blur(imagem_tons_de_cinza, (3, 3))
    mostrar_imagem("img_embacada", img_embacada, teste)

    # aplica thresh
    val, img_thresh = cv.threshold(img_embacada, 0, 255, cv.THRESH_BINARY+cv.THRESH_OTSU)
    mostrar_imagem("img_thresh", img_thresh, teste)

    # aplica operacoes de abertura e fechamento
    kernel = cv.getStructuringElement(cv.MORPH_CROSS,(5,5)) # cruz 5x5
    img_pos_abertura = cv.morphologyEx(img_thresh, cv.MORPH_OPEN, kernel, iterations=20)
    mostrar_imagem("img_pos_abertura", img_pos_abertura, teste)

    img_pos_fechamento = cv.morphologyEx(img_pos_abertura, cv.MORPH_CLOSE, kernel, iterations=2)
    mostrar_imagem("img_pos_fechamento", img_pos_fechamento, teste)

    # aplica deteccao de bordas canny   
    img_pos_canny = cv.Canny(img_pos_fechamento, 50, 150, apertureSize=3)
    mostrar_imagem("img_pos_canny", img_pos_canny, teste)

    # detecta retas no objeto
    raw_pares_rho_theta = cv.HoughLines(img_pos_canny, .5, np.pi/360, 200)
    
    # checa se houve deteccao das retas do objeto
    if raw_pares_rho_theta is None:
        return None
    
    return get_pares_pontos_ordenados(raw_pares_rho_theta)

def detecta_pares_pontos_retas_linha_ref(imagem_tons_de_cinza : cv.typing.MatLike, nome : str, teste : bool = False):
    # aplica embacamento na imagem 
    imagem_embacada = cv.blur(imagem_tons_de_cinza, (3, 3))
    mostrar_imagem(f"pos embacamento {nome}", imagem_embacada, teste)

    # aplica threshold
    val, imagem_binaria_threshold = cv.threshold(imagem_embacada, 0, 255, cv.THRESH_BINARY+cv.THRESH_OTSU)
    mostrar_imagem(f"pos threshhold {nome}", imagem_binaria_threshold, teste)
    if teste:
        print(f"valor threshhold = {val}")

    # operacoes de fechamento e abertura para polir a imagem, variar de acordo
    # kernel = cv.getStructuringElement(cv.MORPH_CROSS,(3,3))
    # imagem_pos_fechamento = cv.morphologyEx(imagem_binaria_threshold, cv.MORPH_CLOSE, kernel, iterations=3)
    # mostrar_imagem(f"pos operacao fechamento {nome}", imagem_pos_fechamento, teste)
    
    # imagem_pos_abertura = cv.morphologyEx(imagem_binaria_threshold, cv.MORPH_OPEN, kernel, iterations=3)
    # mostrar_imagem(f"pos operacao abertura {nome}", imagem_pos_abertura, teste)

    # aplica deteccao de borda canny 
    imagem_pos_canny = cv.Canny(imagem_binaria_threshold, 50, 150, apertureSize=3)
    mostrar_imagem(f"pos filtro canny {nome}", imagem_pos_canny, teste)

    # hough transform para detectar retas
    raw_pares_rho_theta = cv.HoughLines(imagem_pos_canny, .5, np.pi/180, 205)
 
    if raw_pares_rho_theta is None:
        return None
    
    print(f"Qtd. retas detectadas para range ({nome}) = {len(raw_pares_rho_theta)}")
    return get_pares_pontos_ordenados(raw_pares_rho_theta)

def algoritmo0(img, teste = False):
    # salva frame recebido
    cv.imwrite("frame_recebido_algoritmo.png", img) 

    # converte imagem para tons de cinza
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)

    # hsv para fazer mascara de cor
    hsv = cv.cvtColor(img, cv.COLOR_BGR2HSV)
    # lista recebera imagens em escala de cinza das retas de referencia 
    imagens_gray_retas_ref = []
    # lista recebera imagens em cor das retas de referencia
    imagens_cor_retas_ref = []
    # matriz que recebera todas as retas em cor detectadas
    all_lines = np.zeros_like(img)
    # iterar em cada linha de referencia indicada (o padrao sao duas: branca e verde)
    for limites in lista_ranges_linha_ref:
        low, high, nome = limites # limites de cada intervalo de cor
        mask = cv.inRange(hsv, low, high) # cria mascara
        cv2.imwrite(f"mascara-range-{nome}.png", mask)
        cv2.imwrite(f"gray-{nome}.png", gray)
        # aplica mascara na imagem escala de cinza (resultando numa imagem com apenas a reta de ref em escala de cinza devido a mascara)
        imagens_gray_retas_ref.append(cv.bitwise_and(gray, gray, mask=mask))
        cv2.imwrite(f"{nome}-mascara.png", imagens_gray_retas_ref[-1])
        # aplica mascara na imagem colorida (resultando numa imagem com apenas a reta de ref colorida devido a mascara)
        imagens_cor_retas_ref.append(cv.bitwise_and(img, img, mask=mask))
        # coloca o resultado da reta de ref em cores na imagem geral (para fins de visualizacao)
        all_lines = cv.bitwise_or(all_lines, imagens_cor_retas_ref[-1])

    ################### Detecao linhas ref ######################################
    pares_pontos_retas_linha_ref = []
    # detecta os pares pontos (x1, y1) (x2, y2) pelos quais passa a reta para cada linha de referencia
    for idx, imagem_gray in enumerate(imagens_gray_retas_ref):
        nome = lista_ranges_linha_ref[idx][2]
        pares_pontos_linha_atual = detecta_pares_pontos_retas_linha_ref(imagem_gray, nome, teste)
        if pares_pontos_linha_atual is None:
            print(f"Nenhum par de pontos por onde passa uma reta foi encontrado para \"{nome}\"")
        else:
            print(f"Encontrado pelo menos um par de pontos para {nome}")
            pares_pontos_retas_linha_ref.extend(pares_pontos_linha_atual)
    # caso nenhum par de pontos tenha sido encontrado para alguma linha de referencia
    if len(pares_pontos_retas_linha_ref) == 0:
        return COD_NAO_ENCONTROU_RETAS_REF # retorna e encerra o algoritmo


    # para cada par de pontos das retas das linhas de referencia, calcular o coeficiente angular
    angulos_retas_linha_ref = []
    for par in pares_pontos_retas_linha_ref:
        p1, p2 = par
        ang = retorna_angulo_dado_par_pontos(p1, p2)
        angulos_retas_linha_ref.append(ang)
    
    ################### Detecao objeto ######################################
    pares_pontos_objeto = detecta_pares_pontos_retas_objeto(gray, teste)
    if pares_pontos_objeto is None:
        print(f"Nenhum par de pontos foi encontrado para a deteccao com objeto")
        return COD_NAO_ENCONTROU_RETAS_OBJ
    
    angulos_retas_objeto = []
    for par in pares_pontos_objeto:
        p1, p2 = par
        ang = retorna_angulo_dado_par_pontos(p1, p2)
        angulos_retas_objeto.append(ang)

    ################### Comparacao entre angulos objeto e angulos das retas ######################################
    maior_diferenca_angulos = maior_diferenca_abs_elementos_duas_listas(angulos_retas_linha_ref, angulos_retas_objeto)
    print(f"maior diferenca = {maior_diferenca_angulos}")
    return maior_diferenca_angulos