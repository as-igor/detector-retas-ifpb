import re
import subprocess
from datetime import datetime
from params import paths

"""
Este módulo fornece funcionalidades para extrair parâmetros de uma câmera de um arquivo de entrada e
escrevê-los em um arquivo de saída em um formato específico. Ele também inclui a funcionalidade
de executar comandos no sistema operacional para listar controles de uma câmera e processar a saída
desses comandos para extrair parâmetros relevantes.
"""

# Funcoes de extracao de parametros
def extrair_parametros(arquivo_entrada, arquivo_saida):
    """
    Extrai parâmetros de um arquivo de entrada e os escreve em um arquivo de saída.

    :param arquivo_entrada: Caminho do arquivo de entrada contendo os parâmetros.
    :param arquivo_saida: Caminho do arquivo de saída onde os parâmetros serão escritos.
    """
    parametros = {}

    # Lê o arquivo de entrada linha por linha
    with open(arquivo_entrada, 'r') as f:
        linhas = f.readlines()

    # Processa cada linha para extrair parâmetros
    for linha in linhas:
        if ':' not in linha or '->' in linha:
            continue
        parametro, comentario = linha.split(':',  1)
        chave = extract_param_name(parametro)
        valor = extract_actual_value(comentario, 'value')  
        chave = chave.strip().lower().replace(' ', '_')
        parametros[chave] = {'valor': valor, 'comentario': comentario}

    # Escreve os parâmetros extraídos no arquivo de saída
    with open(arquivo_saida, 'w') as f:
        f.write("camera_params = {\n")
        for chave, info in parametros.items():
            f.write(f'    "{chave}": {info["valor"]}, # {info["comentario"].strip()}\n')
        f.write("}\n")

def extract_actual_value(input_string, name):
    """
    Extrai o valor atual de um parâmetro a partir de uma string de entrada.

    :param input_string: A string de entrada contendo o parâmetro.
    :param name: O nome do parâmetro a ser extraído.
    :return: O valor atual do parâmetro ou None se não for encontrado.
    """
    # Usa uma expressão regular para encontrar o valor
    pattern = f'{name}=(\S+)'
    match = re.search(pattern, input_string)

    if match:
        return match.group(1)
    else:
        return None

def extract_param_name(input_string):
    """
    Extrai o nome do parâmetro a partir de uma string de entrada.

    :param input_string: A string de entrada contendo o parâmetro.
    :return: O nome do parâmetro ou None se não for encontrado.
    """
    # Usa uma expressão regular para encontrar o primeiro nome antes do primeiro número
    match = re.search(r'([^\d]+)\s*\d', input_string)

    if match:
        return match.group(1).strip()
    else:
        return None
    

if __name__ == "__main__":
    """
    Executa a função principal se este módulo for executado como script.
    """
    path = paths.path_params['path']
    output_file_path = 'output/path'
    command_output_file = output_file_path

    date = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    list_controls = f'v4l2-ctl -d {path} --list-ctrls'
    initial_comment = f'# Output for command -> {list_controls} <- generated at {date}\n'

    # Executa o comando para listar controles da câmera e salva a saída em um arquivo
    instruction = f'printf "%s" "{initial_comment}" > {command_output_file}'
    subprocess.run(instruction, shell=True)

    instruction = f'{list_controls} >> {command_output_file}'
    subprocess.run(instruction, shell=True)
    
    # Extrai parâmetros do arquivo de saída e escreve em um arquivo Python
    extrair_parametros(command_output_file, "codigo_python/params/camera.py")
