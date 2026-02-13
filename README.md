# Módulo para manipulação de câmeras

## Classe Server

Esta classe compõe de um servidor Flask e uma instancia de câmera para interagir com o hardware.
As rotas estão definidas no construtor.

- `/` - Renderiza uma página com todos os parâmetros ajustáveis da câmera de acordo com o driver V4L2.
- `/change/<param>` - Realiza a interação com o hardware, alterando o valor do parâmetro passado pelo valor especificado na página.
- `/params` - Renderiza um json com o valor atual de todos os parâmetros.
- `/coeficiente/<tipo>` - Roda o algoritmo de detecção das retas especificado em *tipo*.

## Classe Camera

Responsável por ser uma interface com a câmera propriamente dita (hardware). Composta por instâncias de:

- *Config* - Armazena os parâmetros de configuração da câmera, tais como: exposição, balanço de branco, saturação, brilho, contraste, etc.
- *Capture* - Interface que faz a captura das imagens utilizando as implementações da openCV. Vai sempre chamar `self.capture.read()` para capturar uma imagem, por exemplo. A implementação está nos arquivos da openCV, a interface *Capture* existe para que possa ser feitas configurações iniciais customizáveis.
- *Algoritmo* - Instância da classe algoritmo, responsável por trazer os resultados dos algortimos sob os quais devem ser processados os frames.

Possui os métodos de configuração e os métodos de captura, além dos métodos de **update** de valores dos parâmetros, realizados via comandos *shell* aproveitando-se do driver V4L2.

- `open()` Chama método de *Capture* para inicializar a câmera.
- `isOpened()` Chama método de *Capture* para checar se a câmera está aberta.
- `read()` Chama método de *Capture* para capturar um frame.
- `release()` Chama método de *Capture* para desalocar a mémoria utilizada pela instância.
- `configure()` Para cada parâmetro presente na instância de *Config*, chama o método `change_param()` de forma a inicializar os parâmetros da câmera de acordo com os valores presentes.
- `change_param()` Chama o método `run_shell_process()` para alterar o par pâramtro-valor passado no argumento da função. Levanta exceção caso aconteça. Caso sucesso, chama `update_param_value()` para alterar os valores também na instância de *Config*.
- `run_change_shell_process()` Executa o comando que aciona o driver V4L2 e altera o par parâmtro-valor passado no argumento.
- `update_param_value()` Altera o par parâmtro-valor na instância de *Config*
- `check_update()` Checa se há update disponível (utilizado em conjunto com *Server*, a instância de *Server* recebe pedidos de *update* e então seta este atributo)
- `execute_update()` Chama o método `change_param()` para realizar um *update* e torna False a flag que indica se há *update*. O par parâmetro-valor é identificado pelo atributo `self.update_info`.

## Classe Config

Responsável por armazenar e gerenciar os parâmetros de configuração da câmera. Recebe um array de dicionários `params_array` contendo os parâmetros a serem definidos como atributos da classe.

- `__init__(params_array)`: Construtor da classe. Recebe um array de dicionários `params_array` e chama o método `lista_ordenada_parametros()` para cada dicionário. Em seguida, define cada par chave-valor como um atributo da classe.

- `lista_ordenada_parametros(dicionario)`: Método auxiliar que recebe um dicionário `dicionario` e retorna uma lista de tuplas contendo os pares chave-valor ordenados. Os parâmetros que possuem as palavras 'auto' ou 'automatic' em suas chaves são colocados no início da lista, seguidos pelos demais parâmetros.

## Classe Capture

Responsável por compor a classe padrão do cv2 (cv2.VideoCapture) e setar as configurações iniciais presentes em *params/video*

- `open()` é o único método, retorna True caso sucesso em setar as configurações. Ao concluir este método, a câmera permanece ligada.

## Classe Algoritmo

Utilizada para executar os algoritmos, pode ser estendida para compreender quantos algoritmos (tipos) forem necessários.

- `run()` é o método responsável por receber qual tipo de algoritmo deseja ser executado e o frame sobre o qual deve ser executado. Através de blocos `if, elif` identifica qual o tipo de algoritmo deve ser executado e chama o método `execute()` para cada um deles.

- `execute()` é o método responsável por executar um determinado algoritmo e levantar exceção caso ocorra. Recebe um algoritmo e o frame passado para `run()` como argumentos.

- `algoritmo0()` é o método que executa o algoritmo zero. Chama a função definida em *helpers* passando o frame de interesse e retorna um *float* que é a maior diferença encontrada entre as retas após passagem pelo algoritmo.

A partir daqui, cada método adicionado é um tipo de algoritmo.

## Classe Modulo

Possui dois métodos principais: **start** e **rotina**, além de dois métodos auxiliares para a rotina da câmera.

- `__init__(server)`: Construtor da classe. Recebe uma instância da classe `Server` como parâmetro e inicializa os atributos `camera` e `server`.

- `start()`: Método chamado para a execução do módulo. Cria uma thread para rodar o servidor e chama a rotina principal `rotina()` para rodar indefinidamente.

- `rotina()`: Método principal que executa a rotina da câmera. Dentro de um loop infinito, chama os métodos `camera_update_routine()` para verificar e aplicar atualizações na câmera, e `get_camera_frame()` para capturar um frame. Exibe o frame capturado em uma janela chamada "frame" e o salva em um arquivo chamado 'ultimo_fram.png'. Caso ocorra um erro na captura do frame, exibe uma mensagem de erro. O loop é interrompido quando a tecla 'q' é pressionada.

- `camera_update_routine()`: Método auxiliar que verifica se há atualizações disponíveis para a câmera através do método `check_update()` da instância `camera`. Se houver atualizações, chama o método `execute_update()` da instância `camera` para aplicá-las. Exibe mensagens indicando o sucesso ou falha da atualização.

- `get_camera_frame()`: Método auxiliar que captura um frame da câmera. Verifica se a câmera está aberta usando o método `isOpened()` da instância `camera`. Se estiver aberta, chama o método `read()` da instância `camera` para capturar um frame. Retorna uma tupla contendo um valor booleano indicando o sucesso da captura e o frame capturado. Caso ocorra um erro na captura, retorna `False` e `None`.

Quando a execução é cancelada, o programa finaliza com `exit(0)`.

## Estrutura do Projeto

- `camera.py`: Classe principal da câmera (interface com o *hardware*).
- `server.py`: Classe do servidor Flask.
- `algoritmo.py`: Classe base para os algoritmos.
- `algoritmo0.py`: Implementação do algoritmo zero.
- `modulo.py`: Classe do módulo principal (módulo da câmera propriamente dito).
- `config.py`: Classe de configuração.
- `capture.py`: Classe de captura de vídeo.
- `cria_arquivo.py`: Script para criar arquivos de configuração.
- `cliente_leitura_modbus.py`: Cliente para leitura Modbus.
- `constantes.py`: Constantes utilizadas no projeto.
- `funcoes.py`: Funções auxiliares.
- `main.py`: Ponto de entrada do programa.
- `params/`: Diretório contendo arquivos de parâmetros.
- `static/`: Diretório contendo arquivos estáticos (CSS, JS).
- `templates/`: Diretório contendo templates HTML.

## Como executar?

1. Criar ambiente virtual
2. Instalar requirements (ver arquivo requirements.txt)
3. Conectar o seu hardware de vídeo
4. Executar o script `cria_arquivo.py` que está na pasta *helpers*
5. Verificar se o *path* no arquivo *params/paths.py* está correto
6. Lembrar de verificar arquivo de última configuração para não utilizar um arquivo cujas configurações não sejam compatíveis com a câmera em uso.
6.1. Deletar o arquivo de última configuração, se existir, pode ser uma boa opção.
6.2. Qualquer dúvida verificar método `checa_arquivo_ultima_config()` e onde ele é chamado.
7. Executar `python3 main.py`

O servidor será iniciado e você poderá acessar a interface web em `http://localhost:5000`.
