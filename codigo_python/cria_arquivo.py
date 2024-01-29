import re
import subprocess
from datetime import datetime
from params import paths

# Funcoes de extracao de parametros
def extrair_parametros(arquivo_entrada, arquivo_saida):
    parametros = {}

    with open(arquivo_entrada, 'r') as f:
        linhas = f.readlines()

    for linha in linhas:
        if ':' not in linha or '->' in linha:
            continue
        parametro, comentario = linha.split(':', 1)
        chave = extract_property_name(parametro)
        valor = extract_actual_value(comentario, 'value') 
        chave.strip().lower().replace(' ', '_')
        parametros[chave] = {'valor': valor, 'comentario': comentario}

    with open(arquivo_saida, 'w') as f:
        f.write("camera_params = {\n")
        for chave, info in parametros.items():
            f.write(f'    "{chave}": {info["valor"]}, # {info["comentario"].strip()}\n')
        f.write("}\n")

def extract_actual_value(input_string, name):
    # Use a regular expression to find the value
    pattern = f'{name}=(\S+)'
    match = re.search(pattern, input_string)

    if match:
        return match.group(1)
    else:
        return None

def extract_property_name(input_string):
    # Use a regular expression to find the first name before the first number
    match = re.search(r'([^\d]+)\s*\d', input_string)

    if match:
        return match.group(1).strip()
    else:
        return None
    


if __name__ == "__main__":
    path = paths.path_params['path']
    command_output_file = 'codigo_python/cmd.txt'

    date = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    list_controls = f'v4l2-ctl -d {path} --list-ctrls'
    initial_comment = f'# Output for command -> {list_controls} <- generated at {date}\n'

    instructions = f'printf "%s" "{initial_comment}" > {command_output_file}'
    subprocess.run(instructions, shell=True)

    instructions = f'{list_controls} >> {command_output_file}'
    subprocess.run(instructions, shell=True)
    
    extrair_parametros(command_output_file, "codigo_python/params/camera.py")
