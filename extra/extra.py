from typing import Optional
import cv2
import numpy as np
from helpers.funcoes import *
from helpers.algoritmo0 import *
from helpers.instrumentation import BenchmarkStats, DebugRecorder, Profiler

#range_linha_ref_cor = [(lim. inferior), (lim. superior), nome]
range_linha_ref_branca = [(15,0,30), (36, 226, 218), 'linha_ref_branca']
range_linha_ref_verde = [(42,39,41), (91, 255, 111), 'linha_ref_verde']

#min max nome
lista_ranges_linha_ref = [range_linha_ref_verde, range_linha_ref_branca]

def _hough_overlay_pairs(img_shape, nome, edge_img):
    """Executa Hough (apenas para documentação) e retorna pares (x1,y1)-(x2,y2) já corrigidos."""
    saida = aplica_transformada_hough(edge_img, retorna_qtd_matches(nome))
    tratada = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida)
    if tratada is None:
        return None
    pares_xy = retorna_lista_pares_pontos_xy(tratada)
    pares_xy = corrige_lista_pares_pontos_tamanho_imagem(pares_xy, retorna_shape_img(img_shape))
    return pares_xy

def run(img, *, stats: Optional[BenchmarkStats] = None,doc: bool = False, recorder: DebugRecorder | None = None,
        profiler: Profiler | None = None, verbose: bool = True):
    """Executa o pipeline de detecção.

    - doc: salva imagens por etapa em disco (para figuras/relatório)
    - recorder: gerencia o salvamento (pasta doc/..)
    - profiler: coleta tempos por etapa (desligue prints para benchmark)
    - verbose: controla prints (em benchmark use False)

    Para benchmark: doc=False e verbose=False.
    """
    if profiler is None:
        profiler = Profiler(enabled=False)
    if recorder is None:
        recorder = DebugRecorder(enabled=doc, root_dir='doc')

    with profiler.measure('total/frame'):
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        pares_pontos_menor_y = []
        pares_pontos_linhas_ref = []

        # ===== Retas de referência (por cor) =====
        for low, high, nome in lista_ranges_linha_ref:
            # 1) Binarização
            with profiler.measure(f'ref/{nome}/1_mask'):
                mask = retorna_mask_linha_referencia(hsv, low, high, nome)
            if doc:
                recorder.save_image(f'ref_{nome}_01_mask', mask, tag='A')
                # Hough sobre bordas do mask (apenas documentação)
                borda_mask = retorna_bordas(mask, nome)
                pares_xy = _hough_overlay_pairs(img.shape, nome, borda_mask)
                if pares_xy is not None:
                    recorder.save_overlay(
                        f'ref_{nome}_01_mask',
                        mask,
                        overlay_fn=lambda im: desenha_retas_detectadas_imagem(im, pares_xy),
                        tag='B'
                    )
                else:
                    recorder.save_image(f'ref_{nome}_01_mask', mask, tag='B')

            # 2) Filtro mediana
            with profiler.measure(f'ref/{nome}/2_mediana'):
                filtrada = retorna_imagem_filtrada_mediana(mask, nome)
            if doc:
                recorder.save_image(f'ref_{nome}_02_mediana', filtrada, tag='A')
                borda_med = retorna_bordas(filtrada, nome)
                pares_xy = _hough_overlay_pairs(img.shape, nome, borda_med)
                if pares_xy is not None:
                    recorder.save_overlay(
                        f'ref_{nome}_02_mediana',
                        filtrada,
                        overlay_fn=lambda im: desenha_retas_detectadas_imagem(im, pares_xy),
                        tag='B'
                    )
                else:
                    recorder.save_image(f'ref_{nome}_02_mediana', filtrada, tag='B')

            # 3) Canny
            with profiler.measure(f'ref/{nome}/3_canny'):
                borda = retorna_bordas(filtrada, nome)
            if doc:
                recorder.save_image(f'ref_{nome}_03_canny', borda, tag='A')
                pares_xy = _hough_overlay_pairs(img.shape, nome, borda)
                if pares_xy is not None:
                    recorder.save_overlay(
                        f'ref_{nome}_03_canny',
                        borda,
                        overlay_fn=lambda im: desenha_retas_detectadas_imagem(im, pares_xy),
                        tag='B'
                    )
                else:
                    recorder.save_image(f'ref_{nome}_03_canny', borda, tag='B')

            # 4) Transformada de Hough (pipeline principal)
            with profiler.measure(f'ref/{nome}/4_hough'):
                saida_transformada = aplica_transformada_hough(borda, retorna_qtd_matches(nome))
                saida_tratada = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida_transformada)

            if doc:
                recorder.save_image(f'ref_{nome}_04_hough', borda, tag='A')
                if saida_tratada is not None:
                    pares_xy = retorna_lista_pares_pontos_xy(saida_tratada)
                    pares_xy = corrige_lista_pares_pontos_tamanho_imagem(pares_xy, retorna_shape_img(img.shape))
                    recorder.save_overlay(
                        f'ref_{nome}_04_hough',
                        borda,
                        overlay_fn=lambda im: desenha_retas_detectadas_imagem(im, pares_xy),
                        tag='B'
                    )
                else:
                    recorder.save_image(f'ref_{nome}_04_hough', borda, tag='B')

            # se nenhuma reta foi detectada para esta cor
            if saida_tratada is None:
                if verbose:
                    print(f"Não foram detectadas retas para {nome}")
                continue

            # Pós-processamento das retas detectadas (ref)
            pares_xy = retorna_lista_pares_pontos_xy(saida_tratada)
            pares_xy = corrige_lista_pares_pontos_tamanho_imagem(pares_xy, retorna_shape_img(img.shape))
            lista_pares_mesma_linha_ref = filtrar_retas_mesma_linha_ref(pares_xy)
            lista_ordenada = ordena_lista_pares_pontos(lista_pares_mesma_linha_ref, menor_y=True)

            # reta mais acima (menor_y) para a máscara do objeto
            par_pontos_menor_y = lista_ordenada[0]
            pares_pontos_menor_y.append(par_pontos_menor_y)

            # armazena as retas detectadas para esta referência
            pares_pontos_linhas_ref.extend(lista_ordenada)

            if verbose:
                print(f"Foram detectadas {len(lista_ordenada)} retas para {nome}")

        # Se não achou retas de referência
        if len(pares_pontos_linhas_ref) <= 0:
            if stats: stats.mark_ref_fail()
            return COD_NAO_ENCONTROU_RETAS_REF

        # ===== Objeto =====
        with profiler.measure('obj/5_preparacao'):
            img_obj = prepara_imagem_deteccao_objeto(img, pares_pontos_menor_y)
        if doc:
            recorder.save_image('obj_05_preparacao', img_obj, tag='A')

        with profiler.measure('obj/6_deteccao_retas'):
            retas_detectadas_obj = deteccao_retas_objeto(img_obj, profiler=profiler)

        if retas_detectadas_obj is None:
            if verbose:
                print('Não foram encontradas retas para o objeto')
            if doc:
                recorder.save_image('obj_06_deteccao_retas', img_obj, tag='A')
                recorder.save_image('obj_06_deteccao_retas', img_obj, tag='B')
            if stats: stats.mark_obj_fail()
            return COD_NAO_ENCONTROU_RETAS_OBJ

        if doc:
            recorder.save_image('obj_06_deteccao_retas', img_obj, tag='A')
            recorder.save_overlay(
                'obj_06_deteccao_retas',
                img_obj,
                overlay_fn=lambda im: desenha_retas_detectadas_imagem(im, retas_detectadas_obj),
                tag='B'
            )

        if verbose:
            print(f"Foram detectadas {len(retas_detectadas_obj)} retas para objeto")

        # ===== Pós-processamento (ângulos e estimativa) =====
        with profiler.measure('post/7_angulos_e_estimativa'):
            angulos_linhas_ref = retorna_lista_angulos_par_pontos(pares_pontos_linhas_ref)
            angulos_obj = retorna_lista_angulos_par_pontos(retas_detectadas_obj)
            resultado = maior_diferenca_abs_elementos_duas_listas(angulos_linhas_ref, angulos_obj)

        if verbose:
            print(f"linhas_ref{10*'#'}")
            for i, ang in enumerate(angulos_linhas_ref):
                print(f"{i + 1}. {ang}")
            print(f"objeto{10*'#'}")
            for i, ang in enumerate(angulos_obj):
                print(f"{i + 1}. {ang}")
            print(f"diferenca{10*'#'}\n{resultado}")

        # Desenho final (útil no modo normal e para figura final)
        desenha_retas_detectadas_imagem(img, pares_pontos_linhas_ref)
        desenha_retas_detectadas_imagem(img, retas_detectadas_obj)

        if doc:
            recorder.save_image('final_07_resultado', img, tag='A')
            txt = []
            txt.append('Ângulos - linhas de referência:')
            txt.extend([str(a) for a in angulos_linhas_ref])
            txt.append('')
            txt.append('Ângulos - objeto:')
            txt.extend([str(a) for a in angulos_obj])
            txt.append('')
            txt.append(f'Diferença absoluta máxima: {resultado}')
            recorder.save_text('final_07_resultado', '\n'.join(txt), tag='numerico')

        if stats:
            stats.mark_success()
        return img

if __name__ == "__main__":
    img = cv2.imread('ultimo_fram.png', cv2.IMREAD_COLOR)
    run(img)