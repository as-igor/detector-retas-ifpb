from typing import Optional
from helpers.funcoes import *
from helpers.algoritmo0 import *
from helpers.instrumentation import BenchmarkStats, DebugRecorder, Profiler
from typing import Optional
import cv2
import re

#range_linha_ref_cor = [(lim. inferior), (lim. superior), nome]
range_linha_ref_branca = [(8,14,114), (73, 204, 255), 'linha_ref_branca']
range_linha_ref_verde = [(42,39,41), (91, 255, 111), 'linha_ref_verde']

#min max nome
lista_ranges_linha_ref = [range_linha_ref_verde, range_linha_ref_branca]

def _alpha_prefix(idx: int) -> str:
    """
    Retorna prefixo estilo Excel: 0->A_, 1->B_, ..., 25->Z_, 26->AA_, ...
    """
    idx += 1
    s = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        s = chr(ord('A') + rem) + s
    return f"{s}_"

def run(
    img,
    *,
    stats: Optional[BenchmarkStats] = None,
    doc: bool = False,
    recorder: "DebugRecorder | None" = None,
    profiler: "Profiler | None" = None,
    verbose: bool = True
):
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

    # Sequenciador alfabético global (para esta chamada/run)
    doc_idx = 0

    def _doc_stage(base: str) -> str:
        """Gera stage com prefixo alfabético (A_, B_, C_, ...)."""
        nonlocal doc_idx
        prefix = _alpha_prefix(doc_idx)
        doc_idx += 1
        return f"{prefix}{base}"

    def _save_img(base: str, image_mat, tag: str = "A") -> None:
        """Salva imagem com ordem alfabética."""
        if not doc:
            return
        recorder.save_image(_doc_stage(base), image_mat, tag=tag)

    def _save_overlay(base: str, base_img, overlay_fn, tag: str = "B") -> None:
        """Salva imagem com overlay (ordem alfabética)."""
        if not doc:
            return
        # Usa o save_overlay do recorder, que garante BGR e tolera falhas
        recorder.save_overlay(_doc_stage(base), base_img, overlay_fn=overlay_fn, tag=tag)

    def _save_text(base: str, text: str, tag: str = "numerico") -> None:
        """Salva texto com ordem alfabética (resultado numérico também prefixado)."""
        if not doc:
            return
        recorder.save_text(_doc_stage(base), text, tag=tag)

    with profiler.measure('total/frame'):

        # 0) Frame original
        _save_img("frame_original", img, tag="A")
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        pares_pontos_menor_y = []
        pares_pontos_linhas_ref = []

        # ===== Retas de referência (por cor) =====
        for low, high, nome in lista_ranges_linha_ref:
            # 1) Binarização
            with profiler.measure(f'ref/{nome}/1_mask'):
                mask = retorna_mask_linha_referencia(hsv, low, high, nome)
            _save_img(f"ref_{nome}_01_mask", mask, tag="A")

            # 2) Filtro mediana
            with profiler.measure(f'ref/{nome}/2_mediana'):
                filtrada = retorna_imagem_filtrada_mediana(mask, nome)
            _save_img(f"ref_{nome}_02_mediana", filtrada, tag="A")

            # 3) Canny
            with profiler.measure(f'ref/{nome}/3_canny'):
                borda = retorna_bordas(filtrada, nome)
            _save_img(f"ref_{nome}_03_canny", borda, tag="A")

            # 4) Transformada de Hough (pipeline principal)
            with profiler.measure(f'ref/{nome}/4_hough'):
                saida_transformada = aplica_transformada_hough(borda, retorna_qtd_matches(nome))
                saida_tratada = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida_transformada)

            # Documentação (após Hough): base + overlay (se houver)
            _save_img(f"ref_{nome}_04_hough_base", borda, tag="A")
            if doc:
                if saida_tratada is not None:
                    pares_xy_doc = retorna_lista_pares_pontos_xy(saida_tratada)
                    pares_xy_doc = corrige_lista_pares_pontos_tamanho_imagem(
                        pares_xy_doc, retorna_shape_img(img.shape)
                    )
                    _save_overlay(
                        f"ref_{nome}_04_hough_overlay",
                        borda,
                        overlay_fn=lambda im: desenha_retas_detectadas_imagem(im, pares_xy_doc),
                        tag="B"
                    )
                else:
                    _save_img(f"ref_{nome}_04_hough_overlay", borda, tag="B")

            # se nenhuma reta foi detectada para esta cor
            if saida_tratada is None:
                if verbose:
                    print(f"Não foram detectadas retas para {nome}")
                continue

            # Pós-processamento das retas detectadas (ref)
            pares_xy = retorna_lista_pares_pontos_xy(saida_tratada)
            pares_xy = corrige_lista_pares_pontos_tamanho_imagem(pares_xy, retorna_shape_img(img.shape))
            lista_ordenada = ordena_lista_pares_pontos(pares_xy, menor_y=True)

            if verbose:
                print(f"Retas detectadas para {nome}: {len(lista_ordenada)}")

            # reta mais acima (menor_y) para a máscara do objeto
            par_pontos_menor_y = lista_ordenada[0]
            pares_pontos_menor_y.append(par_pontos_menor_y)

            # armazena as retas detectadas para esta referência
            pares_pontos_linhas_ref.extend(lista_ordenada)

            if verbose:
                print(f"Foram detectadas {len(lista_ordenada)} retas para {nome}")

        # Se não achou retas de referência
        if len(pares_pontos_linhas_ref) <= 0:
            if stats:
                stats.mark_ref_fail()
            return COD_NAO_ENCONTROU_RETAS_REF

        # ===== Objeto =====
        with profiler.measure('obj/5_preparacao'):
            img_obj = prepara_imagem_deteccao_objeto(img, pares_pontos_menor_y)
        _save_img("obj_05_preparacao", img_obj, tag="A")

        # Detecção do objeto (agora também documenta etapas internas)
        with profiler.measure('obj/6_deteccao_retas'):
            retas_detectadas_obj = deteccao_retas_objeto(
                img_obj,
                profiler=profiler,
                doc=doc,
                save_img=_save_img,
                save_overlay=_save_overlay,
            )

        if retas_detectadas_obj is None:
            if verbose:
                print('Não foram encontradas retas para o objeto')
            if stats:
                stats.mark_obj_fail()
            return COD_NAO_ENCONTROU_RETAS_OBJ

        # Overlay final das retas do objeto (resultado do passo 6)
        if doc:
            _save_overlay(
                "obj_06_retas_overlay_final",
                img_obj,
                overlay_fn=lambda im: desenha_retas_detectadas_imagem(im, retas_detectadas_obj),
                tag="B"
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
            _save_img("final_07_resultado", img, tag="A")

            txt = []
            txt.append('Ângulos - linhas de referência:')
            txt.extend([str(a) for a in angulos_linhas_ref])
            txt.append('')
            txt.append('Ângulos - objeto:')
            txt.extend([str(a) for a in angulos_obj])
            txt.append('')
            txt.append(f'Diferença absoluta máxima: {resultado}')

            # Resultado numérico também entra na sequência alfabética
            _save_text("final_07_resultado_numerico", '\n'.join(txt), tag="numerico")

        if stats:
            stats.mark_success()

        return img

if __name__ == "__main__":
    img = cv2.imread('ultimo_fram.png', cv2.IMREAD_COLOR)
    run(img)