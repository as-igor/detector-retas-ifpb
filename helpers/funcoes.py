import numpy as np
import cv2
from helpers.constantes import *
from typing import Tuple

def get_xy_coordinates(r_theta_pair : Tuple[float, float]):
    r, theta = r_theta_pair

    a = np.cos(theta)
    b = np.sin(theta)

    # x0 stores the value rcos(theta)
    x0 = a * r

    # y0 stores the value rsin(theta)
    y0 = b * r

    # x1 stores the rounded off value of (rcos(theta)-5000sin(theta))
    x1 = int(x0 + 5000 * (-b))

    # y1 stores the rounded off value of (rsin(theta)+5000cos(theta))
    y1 = int(y0 + 5000 * (a))

    # x2 stores the rounded off value of (rcos(theta)+5000sin(theta))
    x2 = int(x0 - 5000 * (-b))

    # y2 stores the rounded off value of (rsin(theta)-5000cos(theta))
    y2 = int(y0 - 5000 * (a))

    #p1 and p2
    p1 = (x1, y1)
    p2 = (x2, y2)

    return (p1, p2)

def corrige_lista_pares_pontos_tamanho_imagem(lista_pares_pontos_xy : list, img_shape : Tuple[int, int]):
    corrigida = []
    for par in lista_pares_pontos_xy:
        p1, p2 = par
        novo_par = corrige_par_pontos_tamanho_imagem(p1, p2, img_shape)
        corrigida.append(novo_par)
    return corrigida

def corrige_par_pontos_tamanho_imagem(p1 : Tuple[int, int], p2 : Tuple[int, int], img_shape : Tuple[int, int]):
    h, w = img_shape
    m = coeficiente_angular_dado_par_pontos(p1, p2, True)
    x1, y1 = p1
    b = y1 - m * x1
    k1 = (0, int(np.round(b)))
    k2 = (w - 1, int(np.round(m*(w - 1) + b)))
    return (k1, k2)
     
def converte_saida_transformada_hough_para_lista_pares_rho_theta(raw_rho_theta_list):
    if raw_rho_theta_list is None:
        return None
    # a necessidade de fazer essa conversao é porque o output da funcao da transformada é nessa forma:
    # [ [[r0, t0]], [[r1, t1]], ... ,[[rn, tn]] ]
    return [lista[0] for lista in raw_rho_theta_list]

def retorna_lista_pares_pontos_xy(lista_pares_rho_theta : list):
    return [(get_xy_coordinates(par)) for par in lista_pares_rho_theta]

def mostrar_imagem(nome_janela : str, imagem : cv2.typing.MatLike, em_teste : bool):
    if not em_teste:
        return
    cv2.namedWindow(nome_janela, cv2.WINDOW_KEEPRATIO)
    cv2.imshow(nome_janela, imagem)
    cv2.resizeWindow(nome_janela, 700, 700)

def retornou_codigo_erro(codigo):
    codigos_erro = [COD_EXCECAO_ALGORITMO_DETECCAO, COD_NAO_ENCONTROU_RETAS_OBJ, COD_NAO_ENCONTROU_RETAS_REF]
    return codigo in codigos_erro

def valor_medio_coeficiente_angular(algoritmo : callable, tipo : int, frame : cv2.typing.MatLike):
    skips = 0
    acumulador = 0.0
    
    for _ in range(0, NUMERO_EXECUCOES_ALGORITMO):
        resultado_iteracao = algoritmo(tipo, frame)
        if retornou_codigo_erro(resultado_iteracao):
            skips += 1
        else:
            acumulador += resultado_iteracao
    
    valor_medio = 0.0
    validos = NUMERO_EXECUCOES_ALGORITMO - skips
    if validos:
        valor_medio = acumulador / validos
    
    return valor_medio, skips

def coeficiente_angular_dado_par_pontos(p1 : Tuple[int, int], p2 : Tuple[int, int], matematico : bool = True) -> float:
    x1, y1 = p1
    x2, y2 = p2
        
    if x2 == x1:
        return np.inf
    # o plano de coordenadas da imagem tem y positivo para baixo, que é diferente do plano matematico com y positivo para cima
    if matematico:
        return (y2 - y1) / (x2 - x1)
    
    return (y1 - y2) / (x2 - x1)

def dados_reta(p1 : Tuple[int, int], p2 : Tuple[int, int]):
    x1, y1 = p1
    m = coeficiente_angular_dado_par_pontos(p1, p2)
    c = y1 - m * x1
    return m, c
    
def retorna_angulo_dado_par_pontos(p1 : Tuple[int, int], p2 : Tuple[int, int]) -> float:
    m = coeficiente_angular_dado_par_pontos(p1, p2, False)
    # com valor de m, calcular angulo que a reta faz com o eixo das abscissas em graus
    ang = np.arctan(m) * 180. / np.pi
    return ang

def maior_diferenca_abs_elementos_duas_listas(lista1 : list, lista2 : list):
    max_diff = -1
    for el1 in lista1:
        for el2 in lista2:
            max_diff = max(max_diff, abs(el1 - el2))
    return max_diff

def extrair_menor_y_par_pontos(tupla_par_pontos):
    menor_y = min([par[1] for par in tupla_par_pontos])
    return menor_y

def extrair_maior_y_par_pontos(tupla_par_pontos):
    maior_y = max([par[1] for par in tupla_par_pontos])
    return maior_y

def get_pares_pontos_ordenados(saida_transformada_hough):
    lista_pares_rho_theta = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida_transformada_hough)
    # a funcao get_xy_coordinates para cada reta detectada pela tranformada e retorna os pares de pontos por onde passa a reta [(x1, y1) (x2, y2)]
    lista_pares_pontos = [(get_xy_coordinates(par)) for par in lista_pares_rho_theta]
    pares_pontos_ordenados = ordena_lista_pares_pontos(lista_pares_pontos, True)
    return pares_pontos_ordenados

def ordena_lista_pares_pontos(lista_pares_pontos : list, menor_y : bool = True):
    return sorted(lista_pares_pontos, key=extrair_menor_y_par_pontos if menor_y else extrair_maior_y_par_pontos, reverse=False)

def retorna_mascara_dada_reta(coeficiente_angular : float, coeficiente_linear : int, img_shape : Tuple[int, int]):
    img_height, img_width = img_shape
    x_values = np.arange(0, img_width, 1)
    y_values = (coeficiente_angular * x_values + coeficiente_linear).astype('int')
    mask = np.zeros((img_height, img_width), dtype=np.uint8)
    mask = np.where(np.arange(img_height)[:, None] < y_values, 255, 0).astype('uint8')
    return mask

def show_img(imagem, nome_janela : str = None):
    while True:
        key = cv2.waitKey(2)
        if key & 0xFF == ord('q'):
            break
        cv2.imshow("imagem" if nome_janela is None else nome_janela, imagem)

def encontrar_par_pontos_maior_y(lista_pares_pontos):
    lista_ordenada_maior_y_asc = ordena_lista_pares_pontos(lista_pares_pontos, menor_y=False)
    return lista_ordenada_maior_y_asc[-1]

def retorna_mask_linha_referencia(hsv, low, high, nome : str = None):
    mask = cv2.inRange(hsv, low, high)
    nome = 'mask' if nome is None else 'mask ' + nome
    # show_img(mask, nome)
    return mask

def retorna_imagem_filtrada_mediana(img, nome : str = None):
    mediana = cv2.medianBlur(img, 21)
    nome = 'filtro' if nome is None else 'filtro ' + nome
    # show_img(mediana, nome)
    return mediana

def retorna_bordas(img, nome : str = None):
    edge = cv2.Canny(img, 250, 230, None, 7, True)
    nome = 'borda' if nome is None else 'borda ' + nome
    # show_img(edge, nome)
    return edge

def aplica_transformada_hough(img, qtd_matches : int):
    return cv2.HoughLines(img, 1, np.pi / 180., qtd_matches, None, 0, 0)

def comparar_y_coordenada_xy(c1 : Tuple[int, int], c2 : Tuple[int, int]):
    return abs(c1[1] - c2[1]) <= MAIOR_DISTANCIA_Y_ENTRE_RETAS 

def filtrar_retas_mesma_linha_ref(lista_pares_xy : list):
    par_pontos_maior_y = encontrar_par_pontos_maior_y(lista_pares_xy)
    pm1, pm2 = par_pontos_maior_y
    filtrada = []
    for par in lista_pares_xy:
        p1, p2 = par
        if comparar_y_coordenada_xy(pm1, p1) and comparar_y_coordenada_xy(pm2, p2):
            filtrada.append(par)
    return filtrada

def desenha_retas_detectadas_imagem(img, pares_pontos_retas):
    for par in pares_pontos_retas:
        p1, p2 = par
        cv2.line(img, p1, p2, (0, 0, 255), 1, cv2.LINE_AA)