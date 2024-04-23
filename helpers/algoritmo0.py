import cv2
import numpy as np
from helpers.constantes import *
from helpers.funcoes import *


range_linha_ref_branca = [(0,0,135), (179, 15, 255), 'linha_ref_branca']
range_linha_ref_verde = [(63,76,140), (85, 190, 225), 'linha_ref_verde']

matches_detectar_reta = {
    'linha_ref_branca': 150,
    'linha_ref_verde': 180,
    'obj': 170
}
#range_linha_ref_cor = [(lim. inferior), (lim. superior), nome]

#min max nome
lista_ranges_linha_ref = [range_linha_ref_branca]

def algoritmo0(img):

    # 1. Encontrar os pontos das retas das linhas referencia
    # 2. Converter os pontos para pontos da imagem (coordenada y)
    # 3. Iterar em loop por todos os pontos  e ver quais que são da mesma linha de ref. (não ultrapassam MAIOR_DISTANCIA_Y_ENTRE_RETAS)
    # 4. Encontrar angulos das retas
    # 5. Encontrar a reta com menor y (estara mais acima na imagem)
    # 6. Criar uma mascara com base nesta reta, acima dela, aparece, abaixo não (para objeto)
    # 7. Rodar a deteccao de reta no objeto
    # 8. Comparar angulo da reta do objeto com angulo obtido pelas retas

    # Salva frame recebido
    cv2.imwrite("frame_recebido_algoritmo.png", img) 
    img_height = img.shape[0]
    img_width = img.shape[1]
    img_shape =(img_height, img_width)
    # hsv para fazer mascara de cor
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    pares_pontos_menor_y = []
    pares_pontos_linhas_ref = []

    # iterar em cada linha de referencia indicada (o padrao sao duas: branca e verde)
    for ranges_linha_ref in lista_ranges_linha_ref:
        low, high, nome = ranges_linha_ref # limites de cada intervalo de cor
        mask = retorna_mask_linha_referencia(hsv, low, high, nome)
        filtrada = retorna_imagem_filtrada_mediana(mask, nome)
        borda = retorna_bordas(filtrada, nome)
        saida_transformada = aplica_transformada_hough(borda, matches_detectar_reta[nome])
        saida_tratada = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida_transformada)
        
        # caso em que nenhuma reta é detectada
        if saida_tratada is None:
            print(f"Não foram detectadas retas para {nome}")
            continue

        # Converte para xy
        lista_pares_pontos_xy = retorna_lista_pares_pontos_xy(saida_tratada)
        # Corrige lista para tamanho da imagem
        lista_pares_pontos_xy = corrige_lista_pares_pontos_tamanho_imagem(lista_pares_pontos_xy, img_shape)
        # A partir da reta mais abaixo (maior_y), detecta as que pertencem à mesma linha de ref
        lista_pares_mesma_linha_ref = filtrar_retas_mesma_linha_ref(lista_pares_pontos_xy)
        # Ordena os pares de pontos para encontrar a reta mais acima (menor_y) para gerar máscara do objeto
        lista_ordenada_pares_mesma_linha_ref = ordena_lista_pares_pontos(lista_pares_mesma_linha_ref, menor_y=True)
        # Armazena reta mais acima para esta cor
        par_pontos_menor_y = lista_ordenada_pares_mesma_linha_ref[0]
        pares_pontos_menor_y.append(par_pontos_menor_y)
        # Armazena retas detectadas para linha de referencia atual
        pares_pontos_linhas_ref.extend(lista_ordenada_pares_mesma_linha_ref)
        # Informa no terminal
        qtd_retas_detectadas = len(lista_ordenada_pares_mesma_linha_ref)
        print(f"Foram detectadas {qtd_retas_detectadas} retas para {nome}")

    # Caso nenhuma reta tenha sido detectada em algum range de linha de referencia, retorna o codigo respectivo
    qtd_retas_detectadas = len(pares_pontos_linhas_ref)
    if qtd_retas_detectadas <= 0:
        return COD_NAO_ENCONTROU_RETAS_REF
    
    desenha_retas_detectadas_imagem(img, pares_pontos_linhas_ref)
    
    # Das retas com menor y (mais acima na imagem) para cada linha de referencia, identificar a de menor y entre todas
    pares_pontos_menor_y = ordena_lista_pares_pontos(pares_pontos_menor_y, menor_y=True)
    # Aqui 'reta' quer dizer pares de pontos (x1, y1), (x2, y2)
    reta_mais_acima_imagem = pares_pontos_menor_y[0]
    coef_angular, coef_linear = dados_reta(reta_mais_acima_imagem[0], reta_mais_acima_imagem[1])
    mascara_deteccao_objeto = retorna_mascara_dada_reta(coef_angular, coef_linear, img_shape)
    show_img(img, "referencia detectadas")
    img_obj = cv2.bitwise_and(img, img, mask=mascara_deteccao_objeto)
    gray_img_obj = cv2.cvtColor(img_obj, cv2.COLOR_BGR2GRAY)
    # Otsu's thresholding depois de filtro
    filtrada_obj = cv2.medianBlur(gray_img_obj, 9)
    ret, th = cv2.threshold(filtrada_obj, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    bordas_obj = retorna_bordas(th, 'obj')
    saida_transformada = aplica_transformada_hough(bordas_obj, matches_detectar_reta['obj'])
    saida_tratada = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida_transformada)
    
    if saida_tratada is None:
        print('Nenhuma reta detectada para o objeto')
        return COD_NAO_ENCONTROU_RETAS_OBJ

    # Converte para xy
    lista_pares_pontos_xy = retorna_lista_pares_pontos_xy(saida_tratada)
    # Corrige lista para tamanho da imagem
    lista_pares_pontos_xy = corrige_lista_pares_pontos_tamanho_imagem(lista_pares_pontos_xy, img_shape)

    return
        
def encontrar_retas_linha_ref_branca():
    pass