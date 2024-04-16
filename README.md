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

Responsável por setar os paramêtros indicados no argumento *params_array* que é uma lista de dicionários que contém alguns parâmetros. Geralmente são os presentes em *params/camera* e *params/paths*. Cada par chave-valor do dicionário se torna um par atributo-valor da classe.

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

Possui dois métodos principais: **start** e **rotina** e dois métodos auxiliares para a rotina da câmera. O método **start** é chamado para a execução do módulo, ele cria uma thread para rodar o servidor e chama a rotina principal para rodar indefinidamente. Quando a execução é cancelada, o programa finaliza com `exit(0)`.

## Como executar ?

1. Conectar o seu hardware de vídeo
2. Executar o script `cria_arquivo.py` que está na pasta *helpers*
3. Verificar se o *path* no arquivo *params/paths.py* está correto
4. `python3 main.py`
