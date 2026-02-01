import numpy as np
import cv2
from helpers.constantes import *
from typing import Optional, Tuple, List
from helpers.instrumentation import _NoopProfiler, _Timer, Profiler
from typing import Callable, Optional

def get_xy_coordinates(r_theta_pair: Tuple[float, float]) -> PontoXY:
    """
    Calcula as coordenadas XY a partir de um par de valores (r, theta).

    Parâmetros:
    - r_theta_pair (Tuple[float, float]): Uma tupla contendo o valor de r e theta.

    Retorna:
    - PontoXY: Uma tupla de tuplas, onde cada tupla interna contém as coordenadas (x, y) calculadas.
    """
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

def corrige_lista_pares_pontos_tamanho_imagem(lista_pares_pontos_xy : List[RetaPontos], img_shape : Tuple[int, int]):
    """
    Corrige os pares de pontos para que se ajustem ao tamanho da imagem.

    Parâmetros:
    - lista_pares_pontos_xy (List[RetaPontos]): Lista de pares de pontos.
    - img_shape (Tuple[int, int]): Dimensões da imagem (altura, largura).

    Retorna:
    - List[RetaPontos]: Lista de pares de pontos ajustados ao tamanho da imagem.
    """
    corrigida = []
    for par in lista_pares_pontos_xy:
        p1, p2 = par
        novo_par = corrige_par_pontos_tamanho_imagem(p1, p2, img_shape)
        corrigida.append(novo_par)
    return corrigida

def corrige_par_pontos_tamanho_imagem(p1 : PontoXY, p2 : PontoXY, img_shape : Tuple[int, int]):
    """
    Corrige um par de pontos para que se ajuste ao tamanho da imagem.

    Parâmetros:
    - p1 (PontoXY): Primeiro ponto da reta.
    - p2 (PontoXY): Segundo ponto da reta.
    - img_shape (Tuple[int, int]): Dimensões da imagem (altura, largura).

    Retorna:
    - Tuple[PontoXY, PontoXY]: Par de pontos ajustados ao tamanho da imagem.
    """
    w = img_shape[1]
    m = coeficiente_angular_dado_par_pontos(p1, p2, True)
    x1, y1 = p1
    b = y1 - m * x1
    k1 = (0, int(np.round(b)))
    k2 = (w - 1, int(np.round(m*(w - 1) + b)))
    return (k1, k2)
     
def converte_saida_transformada_hough_para_lista_pares_rho_theta(raw_rho_theta_list : List[List[List[Tuple[float, float]]]]):
    """
    Converte a saída da transformada de Hough para uma lista de pares (rho, theta).

    A transformada de Hough retorna uma lista no formato:
    [ [[r0, t0]], [[r1, t1]], ... ,[[rn, tn]] ]
    onde cada elemento interno é uma lista contendo uma tupla (rho, theta).

    Esta função converte essa estrutura para uma lista simples de pares (rho, theta):
    [(r0, t0), (r1, t1), ..., (rn, tn)]

    Parâmetros:
    - raw_rho_theta_list: A lista de saída bruta da transformada de Hough, no formato
                          [ [[r0, t0]], [[r1, t1]], ... ,[[rn, tn]] ].
                          Pode ser None se a transformada não encontrou linhas.

    Retorna:
    - Uma lista de pares (rho, theta) representando as linhas encontradas pela transformada.
      Retorna None se a entrada for None.
    """
    if raw_rho_theta_list is None:
        return None
    
    return [lista[0] for lista in raw_rho_theta_list]


def retorna_lista_pares_pontos_xy(lista_pares_rho_theta : List[Tuple[float, float]]):
    """
    Retorna uma lista de pares de pontos XY a partir de uma lista de pares (rho, theta).

    Parâmetros:
    - lista_pares_rho_theta (List[Tuple[float, float]]): Lista de pares (rho, theta).

    Retorna:
    - List[PontoXY]: Lista de pares de pontos XY.
    """
    return [(get_xy_coordinates(par)) for par in lista_pares_rho_theta]

def mostrar_imagem(nome_janela : str, imagem : cv2.typing.MatLike, em_teste : bool):
    """
    Exibe uma imagem em uma janela nomeada se o modo de teste estiver ativo.

    Parâmetros:
    - nome_janela (str): O nome da janela onde a imagem será exibida.
    - imagem (cv2.typing.MatLike): A imagem a ser exibida.
    - em_teste (bool): Se True, a imagem será exibida; se False, a função retorna sem fazer nada.

    Retorna:
    - None
    """
    if not em_teste:
        return
    cv2.namedWindow(nome_janela, cv2.WINDOW_KEEPRATIO)
    cv2.imshow(nome_janela, imagem)
    cv2.resizeWindow(nome_janela, 700, 700)

def retornou_codigo_erro(codigo : int):
    """
    Verifica se o código fornecido está na lista de códigos de erro.

    Parâmetros:
    - codigo (int): O código a ser verificado.

    Retorna:
    - bool: True se o código estiver na lista de códigos de erro, False caso contrário.
    """
    codigos_erro = [COD_EXCECAO_ALGORITMO_DETECCAO, COD_NAO_ENCONTROU_RETAS_OBJ, COD_NAO_ENCONTROU_RETAS_REF]
    return codigo in codigos_erro

def valor_medio_coeficiente_angular(algoritmo: callable, tipo: int, frame: cv2.typing.MatLike) -> Tuple[float, int]:
    """
    Calcula o valor médio do coeficiente angular retornado por um algoritmo em múltiplas execuções.

    Parâmetros:
    - algoritmo (callable): O algoritmo a ser executado. Deve receber dois parâmetros: 'tipo' (int) e 'frame' (cv2.typing.MatLike).
                            O algoritmo deve retornar um valor float representando o coeficiente angular ou um código de erro (int).
    - tipo (int): O tipo a ser passado para o algoritmo.
    - frame (cv2.typing.MatLike): O frame a ser passado para o algoritmo.

    Retorna:
    - Uma tupla contendo dois valores:
        - O valor médio do coeficiente angular (float) considerando apenas as execuções válidas (que não retornaram código de erro).
        - O número de execuções que foram ignoradas por retornarem código de erro (int).

    A função executa o algoritmo fornecido um número fixo de vezes (definido por NUMERO_EXECUCOES_ALGORITMO).
    Em cada iteração, o resultado retornado pelo algoritmo é verificado. Se for um código de erro (verificado pela função 'retornou_codigo_erro'),
    a iteração é ignorada e um contador de 'skips' é incrementado. Caso contrário, o resultado é acumulado.

    Após todas as iterações, o valor médio é calculado dividindo o acumulador pelo número de execuções válidas (NUMERO_EXECUCOES_ALGORITMO - skips).
    Se não houver execuções válidas, o valor médio será zero.
    """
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

def coeficiente_angular_dado_par_pontos(p1 : PontoXY, p2 : PontoXY, matematico : bool = True) -> float:
    """
    Calcula o coeficiente angular de uma reta dado um par de pontos.

    Parâmetros:
        p1 (PontoXY): O primeiro ponto da reta.
        p2 (PontoXY): O segundo ponto da reta.
        matematico (bool, optional): Indica se o cálculo deve considerar o plano matemático (y positivo para cima) 
                                     ou o plano de coordenadas da imagem (y positivo para baixo). 
                                     O valor padrão é True (plano matemático).

    Retorna:
        float: O coeficiente angular da reta.

    O coeficiente angular é calculado usando a fórmula:
    m = (y2 - y1) / (x2 - x1)

    Se o parâmetro 'matematico' for False, a fórmula é ajustada para considerar o plano de coordenadas da imagem,
    onde o eixo y é positivo para baixo.

    Se os pontos tiverem a mesma coordenada x, a função retorna np.inf para indicar uma reta vertical.
    """
    x1, y1 = p1
    x2, y2 = p2
        
    if x2 == x1:
        return np.inf
        
    if x2 == x1:
        return np.inf
    # o plano de coordenadas da imagem tem y positivo para baixo, que é diferente do plano matematico com y positivo para cima
    if matematico:
        return (y2 - y1) / (x2 - x1)
    
    return (y1 - y2) / (x2 - x1)

def dados_reta(p1 : PontoXY, p2 : PontoXY):
    """
    Calcula o coeficiente angular e linear de uma reta dada por dois pontos ou um par de pontos.

    Parâmetros:
    - p1 (PontoXY | RetaPontos): Primeiro ponto ou par de pontos.
    - p2 (PontoXY | None): Segundo ponto, se disponível.

    Retorna:
    - Tuple[float, float]: Coeficiente angular e linear da reta.
    """
    if p2 is not None:
        x1, y1 = p1
        m = coeficiente_angular_dado_par_pontos(p1, p2)
    else:
        c1, c2 = p1
        x1, y1 = c1
        m = coeficiente_angular_dado_par_pontos(c1, c2)
    
    c = y1 - m * x1
    return m, c

def retorna_lista_angulos_par_pontos(lista_pares_pontos : List[RetaPontos]):
    """
    Retorna uma lista de ângulos formados por pares de pontos com o eixo das abscissas.

    Parâmetros:
    - lista_pares_pontos (List[RetaPontos]): Lista de pares de pontos.

    Retorna:
    - List[float]: Lista de ângulos em graus.
    """
    angulos = []
    for par in lista_pares_pontos:
        p1, p2 = par
        ang = retorna_angulo_dado_par_pontos(p1, p2)
        angulos.append(ang)
    return angulos

def retorna_angulo_dado_par_pontos(p1 : PontoXY, p2 : PontoXY) -> float:
    """
    Calcula o ângulo que uma reta faz com o eixo das abscissas dado um par de pontos.

    Parâmetros:
        p1 (PontoXY): O primeiro ponto da reta.
        p2 (PontoXY): O segundo ponto da reta.

    Retorna:
        float: O ângulo em graus que a reta faz com o eixo das abscissas.

    O ângulo é calculado usando a seguinte sequência de passos:
    1. Calcula o coeficiente angular da reta usando a função `coeficiente_angular_dado_par_pontos`.
       O parâmetro `matematico` é definido como False para considerar o plano de coordenadas da imagem.
    2. Com o valor do coeficiente angular (m), calcula o ângulo em radianos usando a função `arctan`.
    3. Converte o ângulo de radianos para graus multiplicando por 180/π.

    Observação:
    - A função `coeficiente_angular_dado_par_pontos` é usada para calcular o coeficiente angular da reta.
    - O ângulo retornado está no intervalo [-90, 90] graus.
    """
    m = coeficiente_angular_dado_par_pontos(p1, p2, False)
    # com valor de m, calcular angulo que a reta faz com o eixo das abscissas em graus
    ang = np.arctan(m) * 180. / np.pi
    return ang

def maior_diferenca_abs_elementos_duas_listas(lista1 : List[float], lista2 : List[float]):
    """
    Calcula a maior diferença absoluta entre os elementos de duas listas.

    Parâmetros:
    - lista1 (List[float]): Primeira lista de elementos.
    - lista2 (List[float]): Segunda lista de elementos.

    Retorna:
    - float: Maior diferença absoluta encontrada entre os elementos das duas listas.
    """
    max_diff = -1
    for el1 in lista1:
        for el2 in lista2:
            max_diff = max(max_diff, abs(el1 - el2))
    return max_diff

def extrair_menor_y_par_pontos(tupla_par_pontos : PontoXY):
    """
    Extrai o menor valor de y de um par de pontos.

    Parâmetros:
    - tupla_par_pontos (PontoXY): Par de pontos.

    Retorna:
    - int: Menor valor de y encontrado no par de pontos.
    """
    menor_y = min([par[1] for par in tupla_par_pontos])
    return menor_y

def extrair_maior_y_par_pontos(tupla_par_pontos : PontoXY):
    """
    Extrai o maior valor de y de um par de pontos.

    Parâmetros:
    - tupla_par_pontos (PontoXY): Par de pontos.

    Retorna:
    - int: Maior valor de y encontrado no par de pontos.
    """
    maior_y = max([par[1] for par in tupla_par_pontos])
    return maior_y

def get_pares_pontos_ordenados(saida_transformada_hough):
    """
    Obt��m pares de pontos ordenados a partir da saída da transformada de Hough.
    
    Parâmetros:
    - saida_transformada_hough: Saída da transformada de Hough que contém informações das linhas detectadas.
    
    Retorna:
    - Uma lista de pares de pontos ordenados de acordo com o eixo y.
    """
    lista_pares_rho_theta = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida_transformada_hough)
    # a funcao get_xy_coordinates para cada reta detectada pela tranformada e retorna os pares de pontos por onde passa a reta [(x1, y1) (x2, y2)]
    lista_pares_pontos = [(get_xy_coordinates(par)) for par in lista_pares_rho_theta]
    pares_pontos_ordenados = ordena_lista_pares_pontos(lista_pares_pontos, True)
    return pares_pontos_ordenados

def ordena_lista_pares_pontos(lista_pares_pontos : List[RetaPontos], menor_y : bool = True):
    """
    Ordena uma lista de pares de pontos baseada na coordenada y.
    
    Parâmetros:
    - lista_pares_pontos: Lista contendo pares de pontos (x1, y1), (x2, y2).
    - menor_y: Booleano que indica se a ordenação deve ser feita pelo menor y (True) ou maior y (False).
    
    Retorna:
    - Lista de pares de pontos ordenada.
    """
    return sorted(lista_pares_pontos, key=extrair_menor_y_par_pontos if menor_y else extrair_maior_y_par_pontos, reverse=False)

def retorna_mascara_dada_reta(coeficiente_angular : float, coeficiente_linear : float, img_shape : Tuple[int, int]):
    """
    Retorna uma máscara de imagem onde os pixels acima da reta são brancos e os abaixo são pretos.
    
    Parâmetros:
    - coeficiente_angular: Coeficiente angular da reta.
    - coeficiente_linear: Coeficiente linear da reta.
    - img_shape: Tupla contendo as dimensões da imagem (altura, largura).
    
    Retorna:
    - Uma matriz representando a máscara da imagem.
    """
    img_height, img_width = img_shape
    x_values = np.arange(0, img_width, 1)
    y_values = (coeficiente_angular * x_values + coeficiente_linear).astype('int')
    mask = np.zeros((img_height, img_width), dtype=np.uint8)
    mask = np.where(np.arange(img_height)[:, None] < y_values, 255, 0).astype('uint8')
    return mask

def show_img(imagem : cv2.typing.MatLike, nome_janela : str = None):
    """
    Exibe uma imagem em uma janela de visualização até que a tecla 'q' seja pressionada.
    
    Parâmetros:
    - imagem: Imagem a ser exibida.
    - nome_janela: Nome opcional para a janela de visualização.
    """
    while True:
        key = cv2.waitKey(2)
        if key & 0xFF == ord('q'):
            break
        cv2.imshow("imagem" if nome_janela is None else nome_janela, imagem)

def encontrar_par_pontos_maior_y(lista_pares_pontos : List[RetaPontos]):
    """
    Encontra o par de pontos com o maior valor de y na lista.
    
    Parâmetros:
    - lista_pares_pontos: Lista de pares de pontos.
    
    Retorna:
    - Par de pontos com o maior valor de y.
    """
    lista_ordenada_maior_y_asc = ordena_lista_pares_pontos(lista_pares_pontos, menor_y=False)
    return lista_ordenada_maior_y_asc[-1]

def encontrar_par_pontos_menor_y(lista_pares_pontos : List[RetaPontos]):
    """
    Encontra o par de pontos com o menor valor de y na lista.
    
    Parâmetros:
    - lista_pares_pontos: Lista de pares de pontos.
    
    Retorna:
    - Par de pontos com o menor valor de y.
    """
    lista_ordenada_menor_y_asc = ordena_lista_pares_pontos(lista_pares_pontos, menor_y=True)
    return lista_ordenada_menor_y_asc[0]

def retorna_mask_linha_referencia(hsv : cv2.typing.MatLike, low : Tuple[int, int, int], high : Tuple[int, int, int], nome : str = None) -> cv2.typing.MatLike:
    """
    Retorna uma máscara binária para a imagem HSV com base nos limites de cor especificados.
    
    Parâmetros:
    - hsv: Imagem no espaço de cor HSV.
    - low: Tupla com os valores mínimos de H, S e V.
    - high: Tupla com os valores máximos de H, S e V.
    - nome: Nome opcional para identificação.
    
    Retorna:
    - Máscara binária da imagem.
    """
    mask = cv2.inRange(hsv, low, high)
    nome = 'mask' if nome is None else 'mask ' + nome
    # show_img(mask, nome)
    return mask

def retorna_imagem_filtrada_mediana(img : cv2.typing.MatLike, nome : str = None) -> cv2.typing.MatLike:
    """
    Aplica o filtro da mediana na imagem e retorna a imagem filtrada.

    O filtro da mediana é um filtro não linear que reduz o ruído na imagem, preservando as bordas.
    Ele substitui o valor de cada pixel pela mediana dos pixels vizinhos dentro de uma janela deslizante.

    Parâmetros:
        img (cv2.typing.MatLike): A imagem de entrada na qual o filtro será aplicado.
        nome (str, opcional): Um nome opcional para identificar a imagem filtrada. O valor padrão é None.

    Retorna:
        cv2.typing.MatLike: A imagem filtrada após a aplicação do filtro da mediana.
   """
    mediana = cv2.medianBlur(img, 21)
    nome = 'filtro' if nome is None else 'filtro ' + nome
    # show_img(mediana, nome)
    return mediana

def retorna_bordas(img : cv2.typing.MatLike, nome : str = None) -> cv2.typing.MatLike:
    """
    Detecta e retorna as bordas na imagem usando o algoritmo de Canny.

    Parâmetros:
    - img (cv2.typing.MatLike): Imagem de entrada.
    - nome (str | None): Nome opcional para a janela de visualização.

    Retorna:
    - cv2.typing.MatLike: Imagem com as bordas detectadas.
    """
    edge = cv2.Canny(img, 250, 230, None, 7, True)
    nome = 'borda' if nome is None else 'borda ' + nome
    # show_img(edge, nome)
    return edge

def aplica_transformada_hough(img : cv2.typing.MatLike, qtd_matches : int):
    """
    Aplica a transformada de Hough na imagem para detecção de linhas.

    Parâmetros:
    - img (cv2.typing.MatLike): Imagem de entrada.
    - qtd_matches (int): Quantidade de matches necessários para considerar uma reta.

    Retorna:
    - Resultado da transformada de Hough.
    """
    return cv2.HoughLines(img, 1, np.pi / (180 * FRACAO_GRAU), qtd_matches, None, 0, 0)

def comparar_y_coordenada_xy(c1: PontoXY, c2: PontoXY):
    """
    Compara as coordenadas y de dois pontos para verificar se estão dentro de uma tolerância definida.

    Parâmetros:
    - c1 (PontoXY): Primeiro ponto.
    - c2 (PontoXY): Segundo ponto.

    Retorna:
    - bool: True se a diferença entre as coordenadas y dos pontos está dentro da tolerância, False caso contrário.
    """
    return abs(c1[1] - c2[1]) <= MAIOR_DISTANCIA_Y_ENTRE_RETAS

def desenha_retas_detectadas_imagem(img : cv2.typing.MatLike, pares_pontos_retas : List[RetaPontos]):
    """
    Desenha retas detectadas em uma imagem.

    Esta função percorre uma lista de pares de pontos que representam retas e desenha essas retas na imagem fornecida.

    Parâmetros:
    - img (cv2.typing.MatLike): A imagem na qual as retas serão desenhadas.
    - pares_pontos_retas (List[RetaPontos]): Uma lista de pares de pontos (x1, y1), (x2, y2) que representam as retas a serem desenhadas.

    Retorna:
    - Não retorna nada. Modifica a imagem original passada como parâmetro.
    """
    for par in pares_pontos_retas:
        p1, p2 = par
        cv2.line(img, p1, p2, (255, 255, 0), 3, cv2.LINE_AA)

def retorna_qtd_matches(nome : str):
    """
    Retorna a quantidade de matches para a detecção de retas.

    Parâmetros:
    - nome (str): O nome da configuração de matches.

    Retorna:
    - int: A quantidade de matches configurada para a detecção de retas.
    """
    return MATCHES_DETECTAR_RETA.get(nome, VALOR_DEFAULT_MATCHES)

def retorna_shape_img(img_shape : cv2.typing.MatShape):
    """
    Desenha retas detectadas em uma imagem.

    Esta função percorre uma lista de pares de pontos que representam retas e desenha essas retas na imagem fornecida.

    Parâmetros:
    - img (cv2.typing.MatLike): A imagem na qual as retas serão desenhadas.
    - pares_pontos_retas (List[RetaPontos]): Uma lista de pares de pontos (x1, y1), (x2, y2) que representam as retas a serem desenhadas.

    Retorna:
    - Não retorna nada. Modifica a imagem original passada como parâmetro.
    """
    return (img_shape[0], img_shape[1])

def prepara_imagem_deteccao_objeto(img : cv2.typing.MatLike, pares_pontos_menor_y : List[RetaPontos]):
    """
    Retorna a forma da imagem.

    Esta função retorna a forma da imagem fornecida, que é uma tupla contendo a altura e a largura da imagem.

    Parâmetros:
    - img_shape (cv2.typing.MatShape): A forma da imagem.

    Retorna:
    - Tuple[int, int]: Uma tupla contendo a altura e a largura da imagem.
    """
    # Aqui 'reta' quer dizer pares de pontos (x1, y1), (x2, y2)
    reta_mais_acima_imagem = encontrar_par_pontos_menor_y(pares_pontos_menor_y)
    cv2.line(img, reta_mais_acima_imagem[0], reta_mais_acima_imagem[1], (0, 0, 255), 3, cv2.LINE_AA)
    cv2.imshow("Reta mais acima", img)
    coef_angular, coef_linear = dados_reta(reta_mais_acima_imagem[0], reta_mais_acima_imagem[1])
    
    # Obtém a máscara para deixar apenas o objeto na imagem
    mascara_deteccao_objeto = retorna_mascara_dada_reta(coef_angular, coef_linear, retorna_shape_img(img.shape))
    img_obj = cv2.bitwise_and(img, img, mask=mascara_deteccao_objeto)
    return img_obj

def deteccao_retas_objeto(
    img: cv2.typing.MatLike,
    profiler: "Profiler | None" = None,
    *,
    doc: bool = False,
    save_img: Optional[Callable[[str, any, str], None]] = None,
    save_overlay: Optional[Callable[[str, any, Callable, str], None]] = None,
):
    """
    Detecta retas em um objeto na imagem fornecida.

    Esta função processa uma imagem para identificar e retornar as retas nas bordas do objeto de interesse. O processo inclui a conversão da imagem para escala de cinza, aplicação de um filtro mediano, thresholding de Otsu, detecção de bordas usando o algoritmo de Canny, e finalmente, a aplicação da Transformada de Hough para identificar as retas.

    Parâmetros:
    - img (cv2.typing.MatLike): A imagem de entrada na qual a detecção de retas será realizada.
    - profiler (opcional): Objeto de instrumentação para benchmark. Espera-se que implemente
      o método `measure(label: str)` retornando um context manager. Se None, não mede tempos.

    Retorna:
    - List[RetaPontos] | None: Uma lista de pares de pontos (x1, y1), (x2, y2) que representam as retas detectadas. Retorna None se nenhuma reta for detectada.

    Considerações:
    - A imagem de entrada deve ser uma imagem colorida.
    - A função retorna as retas em coordenadas de imagem, onde o ponto (0,0) está no canto superior esquerdo.
    - O processo de detecçao de retas é sensível aos parâmetros utilizados no filtro mediano, thresholding de Otsu e na Transformada de Hough. Ajustes nesses parâmetros podem ser necessários para obter resultados ótimos.
    """

    # Helpers no-op (para manter compatibilidade quando doc=False)
    def _noop_img(*args, **kwargs):  # noqa
        return None

    def _noop_overlay(*args, **kwargs):  # noqa
        return None

    if save_img is None:
        save_img = _noop_img
    if save_overlay is None:
        save_overlay = _noop_overlay

    # Helper: retorna um context manager de medição ou um no-op
    def _m(step: str):
        return profiler.measure(step) if profiler is not None else _Timer(_NoopProfiler(), step)

    # 6.1) Imagem gray para trabalhar com imagem em um canal
    with _m("objeto.cvtColor_bgr2gray"):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if doc:
        save_img("obj_06_01_gray", gray, "A")

    # 6.2) Filtro mediana na imagem
    with _m("objeto.median_blur"):
        filtrada = cv2.medianBlur(gray, 9)
    if doc:
        save_img("obj_06_02_mediana", filtrada, "A")

    # 6.3) Otsu's thresholding depois de filtro
    with _m("objeto.otsu_threshold"):
        _, th = cv2.threshold(filtrada, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if doc:
        save_img("obj_06_03_otsu", th, "A")

    # 6.4)Deteccao de bordas
    with _m("objeto.canny_bordas"):
        bordas_obj = retorna_bordas(th, 'obj')
    if doc:
        save_img("obj_06_04_canny", bordas_obj, "A")

    # 6.5) Transformada de Hough para deteccao de retas
    with _m("objeto.hough_transform"):
        saida_transformada = aplica_transformada_hough(bordas_obj, retorna_qtd_matches('obj'))
        saida_tratada = converte_saida_transformada_hough_para_lista_pares_rho_theta(saida_transformada)

    # Documentação do Hough (base + overlay)
    if doc:
        save_img("obj_06_05_hough_base", bordas_obj, "A")
        if saida_tratada is not None:
            pares_xy_doc = retorna_lista_pares_pontos_xy(saida_tratada)
            pares_xy_doc = corrige_lista_pares_pontos_tamanho_imagem(
                pares_xy_doc, retorna_shape_img(img.shape)
            )
            save_overlay(
                "obj_06_05_hough_overlay",
                bordas_obj,
                overlay_fn=lambda im: desenha_retas_detectadas_imagem(im, pares_xy_doc),
                tag="B",
            )
        else:
            save_img("obj_06_05_hough_overlay", bordas_obj, "B")

    # Checa se foi detectada alguma reta
    if saida_tratada is None:
        return None

    # 6.6) Converte para xy + corrige tamanho
    with _m("objeto.posprocess_xy"):
        lista_pares_pontos_xy = retorna_lista_pares_pontos_xy(saida_tratada)

        # Corrige lista para tamanho da imagem
        lista_pares_pontos_xy = corrige_lista_pares_pontos_tamanho_imagem(
            lista_pares_pontos_xy,
            retorna_shape_img(img.shape)
        )

    return lista_pares_pontos_xy
