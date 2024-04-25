import cv2
import numpy as np
from helpers.funcoes import *
from helpers.algoritmo0 import *

#range_linha_ref_cor = [(lim. inferior), (lim. superior), nome]
range_linha_ref_branca = [(45,0,215), (179, 15, 255), 'linha_ref_branca']
range_linha_ref_verde = [(58,33,158), (91, 255, 218), 'linha_ref_verde']
mancha = [(86,136,40), (98, 255, 190)]

#min max nome
lista_ranges_linha_ref = [range_linha_ref_verde, range_linha_ref_branca]

def run(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    pares_pontos_menor_y = []
    pares_pontos_linhas_ref = []

    # Iterar em cada linha de referencia indicada (o padrao sao duas: branca e verde)
    for ranges_linha_ref in lista_ranges_linha_ref:
        low, high, nome = ranges_linha_ref # limites de cada intervalo de cor
        mask = retorna_mask_linha_referencia(hsv, low, high, nome)
        filtrada = retorna_imagem_filtrada_mediana(mask, nome)
        borda = retorna_bordas(filtrada, nome)
        saida_transformada = aplica_transformada_hough(borda, retorna_qtd_matches(nome))
        saida_tratada = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida_transformada)
        
        # caso em que nenhuma reta é detectada
        if saida_tratada is None:
            print(f"Não foram detectadas retas para {nome}")
            continue

        # Converte para xy
        lista_pares_pontos_xy = retorna_lista_pares_pontos_xy(saida_tratada)
        
        # Corrige lista para tamanho da imagem
        lista_pares_pontos_xy = corrige_lista_pares_pontos_tamanho_imagem(lista_pares_pontos_xy, retorna_shape_img(img.shape))
        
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
    
    # A partir daqui inicia-se a detecção das retas do objeto
    img_obj = prepara_imagem_deteccao_objeto(img, pares_pontos_menor_y)
    # mask_mancha = ~retorna_mask_linha_referencia(hsv, mancha[0], mancha[1], 'mancha')
    # img_obj = cv2.bitwise_and(img_obj, img_obj, mask=mask_mancha)
    # show_img(mask_mancha)
    # show_img(img_obj)
    retas_detectadas_obj = deteccao_retas_objeto(img_obj)
    
    if retas_detectadas_obj is None:
        print('Não foram encontradas retas para o objeto')
        return COD_NAO_ENCONTROU_RETAS_OBJ

    # Informa no terminal
    qtd_retas_detectadas = len(retas_detectadas_obj)
    print(f"Foram detectadas {qtd_retas_detectadas} retas para objeto")
    # Fim deteccao objeto
        
    # Angulos retas linhas ref
    angulos_linhas_ref = retorna_lista_angulos_par_pontos(pares_pontos_linhas_ref)

    # Angulos retas obj
    angulos_obj = retorna_lista_angulos_par_pontos(retas_detectadas_obj)

    resultado = maior_diferenca_abs_elementos_duas_listas(angulos_linhas_ref, angulos_obj)
    
    print(f"linhas_ref{10*'#'}")
    for i, ang in  enumerate(angulos_linhas_ref):
        print(f"{i + 1}. {ang}")
    print(f"objeto{10*'#'}")
    for i, ang in  enumerate(angulos_obj):
        print(f"{i + 1}. {ang}")
    print(f"diferenca{10*'#'}\n{resultado}")

    # Desenho
    desenha_retas_detectadas_imagem(img, pares_pontos_linhas_ref)
    desenha_retas_detectadas_imagem(img, retas_detectadas_obj)
    show_img(img, "retas detectadas")

if __name__ == "__main__":
    img = cv2.imread('ultimo_fram.png', cv2.IMREAD_COLOR)
    run(img)