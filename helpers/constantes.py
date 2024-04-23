from typing import Tuple, List

PontoXY = Tuple[int, int]
RetaPontos = Tuple[Tuple[int, int], Tuple[int, int]]

COD_NAO_ENCONTROU_RETAS_REF = 20000
COD_NAO_ENCONTROU_RETAS_OBJ = 20001
COD_EXCECAO_ALGORITMO_DETECCAO = 30000
NUMERO_EXECUCOES_ALGORITMO = 5
PATH_ULTIMA_CONFIGURACAO_PARAMETROS_CAMERA = 'params/ultima_config_camera.json'
MAIOR_DISTANCIA_Y_ENTRE_RETAS = 20

MATCHES_DETECTAR_RETA = {
    'linha_ref_branca': 150,
    'linha_ref_verde': 180,
    'obj': 170
}

VALOR_DEFAULT_MATCHES = 150