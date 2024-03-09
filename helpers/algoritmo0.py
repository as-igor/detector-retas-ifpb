import cv2 as cv
import numpy as np

COD_NAO_ENCONTROU_RETAS_REF = -20000
COD_NAO_ENCONTROU_RETAS_OBJ = -20001

def mostrar_imagem(nome_janela, imagem, em_teste):
    if not em_teste:
        return
    cv.imshow(nome_janela, imagem)

def get_xy_coordinates(r_theta_pair):
    r, theta = r_theta_pair

    a = np.cos(theta)
    b = np.sin(theta)

    # x0 stores the value rcos(theta)
    x0 = a * r

    # y0 stores the value rsin(theta)
    y0 = b * r

    # x1 stores the rounded off value of (rcos(theta)-1000sin(theta))
    x1 = int(x0 + 1000*(-b))

    # y1 stores the rounded off value of (rsin(theta)+1000cos(theta))
    y1 = int(y0 + 1000*(a))

    # x2 stores the rounded off value of (rcos(theta)+1000sin(theta))
    x2 = int(x0 - 1000*(-b))

    # y2 stores the rounded off value of (rsin(theta)-1000cos(theta))
    y2 = int(y0 - 1000*(a))

    #p1 and p2
    p1 = (x1, y1)
    p2 = (x2, y2)
    return p1, p2
    
def deteccao_retas_objeto(imagem_tons_de_cinza, teste = False):
    # aplica blurr
    obj_blurred = cv.blur(imagem_tons_de_cinza, (3, 3))
    mostrar_imagem("obj_blurred", obj_blurred, teste)

    # aplica thresh
    val, obj_thresh = cv.threshold(obj_blurred, 0, 255, cv.THRESH_BINARY+cv.THRESH_OTSU)
    mostrar_imagem("obj_thresh", obj_thresh, teste)
    print(f"Threshol val objeto = {val}")

    # aplica operacoes de abertura e fechamento
    kernel = cv.getStructuringElement(cv.MORPH_CROSS,(5,5))
    obj_opening = cv.morphologyEx(obj_thresh, cv.MORPH_OPEN, kernel, iterations=20)
    mostrar_imagem("obj_opening", obj_opening, teste)

    obj_closing = cv.morphologyEx(obj_opening, cv.MORPH_CLOSE, kernel, iterations=2)
    mostrar_imagem("obj_closing", obj_closing, teste)

    # aplica deteccao de bordas canny   
    obj_canny = cv.Canny(obj_closing, 50, 150, apertureSize=3)
    mostrar_imagem("obj_canny", obj_canny, teste)

    # detecta retas no objeto
    obj_lines = cv.HoughLines(obj_canny, .5, np.pi/360, 200)
    
    # informa retas do objeto
    if obj_lines is not None:
        print(f"Qtd. retas obj = {len(obj_lines)}")
    else:
        print(f"Nao foram encontradas retas para o objeto (porta). Verificar processamento de imagem.")
        return None
    
    # aplica-se a funcao get_xy_coordinates para cada reta detectada pela tranformada e retorna os pares de pontos por onde passa a reta [(x1, y1) (x2, y2)]
    # a necessidade de utilizar o indice 0 é por que o output das retas pela transformada é:
    # [ [[r0, t0]], [[r1, t1]], ... ,[[rn, tn]] ]
    # lista de retas em que cada reta é uma lista de pares [ri, ti]
    pares_pontos = sorted([(get_xy_coordinates(rho_theta[0])) for rho_theta in obj_lines], key=lambda tup: max(tup, key=lambda coord: coord[1]))
    return pares_pontos

def deteccao_retas_linha_referencia(imagem_tons_de_cinza, nome, teste = False):
    # aplica blurr 
    blurred_line = cv.blur(imagem_tons_de_cinza, (3, 3))
    mostrar_imagem(f"blurr {nome}", blurred_line, teste)

    # aplica threshold
    val, thresh_line = cv.threshold(blurred_line, 0, 255, cv.THRESH_BINARY+cv.THRESH_OTSU)
    mostrar_imagem(f"threshhold {nome}", thresh_line, teste)
    if teste:
        print(f"valor threshhold = {val}")

    # operacoes de fechamento e abertura para polir a imagem, variar de acordo
    # kernel = cv.getStructuringElement(cv.MORPH_CROSS,(3,3))
    # closing_line = cv.morphologyEx(thresh_line, cv.MORPH_CLOSE, kernel, iterations=3)
    # mostrar_imagem(f"operacao fechamento {nome}", closing_line, teste)
    
    # opening_line = cv.morphologyEx(thresh_line, cv.MORPH_OPEN, kernel, iterations=3)
    # mostrar_imagem(f"operacao abertura {nome}", opening_line, teste)

    # deteccao de borda 
    canny_line = cv.Canny(thresh_line, 50, 150, apertureSize=3)
    mostrar_imagem(f"bordas {nome}", canny_line, teste)

    # hough transform para pegar as retas
    rho_theta = cv.HoughLines(canny_line, .5, np.pi/450, 140)

    # processamento para pegar os pontos por onde passa a reta da linha de referencia (entre dois pontos passa uma reta) 
    if rho_theta is not None:
        print(f"Qtd. retas para range ({nome}) = {len(rho_theta)}")
    else:
        print(f"Nao foram encontradas retas para range ({nome}).")
        return None
    return sorted([(get_xy_coordinates(rho_theta_pair[0])) for rho_theta_pair in rho_theta], key=lambda tup: max(tup, key=lambda coord: coord[1]))


# Definindo as variáveis de cores
blue = (0, 0, 255)
red = (255, 0, 0)
green = (0, 255, 0)
magenta = (255, 0, 255)
cyan = (0, 255, 255)
yellow = (255, 255, 0)

# Lista 'colors'
colors = [blue, red, green, magenta, cyan, yellow]

range_linha_ref_verde = [(80,15,69), (85, 60, 105), 'linha ref. verde']
#range_linha_ref_cor = [(lim. inferior), (lim. superior, nome)]

#min max nome
lista_ranges_linha_ref = [range_linha_ref_verde]

def algoritmo0(img, teste = False):
    cv.imwrite("leitura_executada_deteccao.png", img)
    mostrar_imagem("imagem_camera", img, teste)

    # Convert the img to grayscale
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    # mostrar_imagem("tons_de_cinza", gray, teste)

    hsv = cv.cvtColor(img, cv.COLOR_BGR2HSV) # hsv para fazer mascara
    imagens_gray_retas_ref = [] # lista recebera imagens em escala de cinza das retas de referencia
    imagens_cor_retas_ref = [] # lista recebera imagens em cor das retas de referencia
    all_lines = np.zeros_like(img) # matriz que recebera todas as imagens em cor detectadas
    for limites in lista_ranges_linha_ref: # para cada linha de referencia indicada, realizar processamento
        low, high, _ = limites # limites
        mask = cv.inRange(hsv, low, high) # cria mascara
        imagens_gray_retas_ref.append(cv.bitwise_and(gray, gray, mask=mask)) # aplica mascara na imagem escala de cinza
        imagens_cor_retas_ref.append(cv.bitwise_and(img, img, mask=mask)) # aplica mascara na imagem escala de cor
        all_lines = cv.bitwise_or(all_lines, imagens_cor_retas_ref[-1]) # agrega na imagem que ocntem todas as cores

    # vazios para serem preenchidos com valores
    angulos_retas_ref = []
    pontos_retas_ref = []

    # pega imagem em escala de cinza que contem apenas as retas de ref, filtradas pelas cores passadas em ref_line_color_limits
    for idx, imagem_gray in enumerate(imagens_gray_retas_ref):
        nome = lista_ranges_linha_ref[idx][2]
        pares_pontos = deteccao_retas_linha_referencia(imagem_gray, nome, teste)
        if pares_pontos is not None:
            pontos_retas_ref.extend(pares_pontos)

    if len(pontos_retas_ref) == 0:
        print(f"Nenhum par de pontos foi encontrado com os limites / processamento realizado para os ranges de cor das retas de referencia")
        return COD_NAO_ENCONTROU_RETAS_REF

    ################### Angulos de cada reta de referência ######################################
    # para cada par de pontos das retas de referencia, calcular o coeficiente angular
    for num, par in enumerate(pontos_retas_ref):
        p1, p2 = par
        x1, y1 = p1
        x2, y2 = p2
        
        m = 0
        if x2 == x1:
            m = np.inf
        else:
            m = (y2 - y1) / (x2 - x1)

        # com valor de m, calcular angulo em graus
        ang = np.arctan(m) * 180. / np.pi
        angulos_retas_ref.append(ang) # adicionar aos angulos encontrados para cada reta das linhas de referencia
        cv.line(all_lines, p1, p2, colors[num % len(colors)], 2) # desenha reta passando entre pontos com cor indicada
    
    mostrar_imagem(f"retas de referencia detectadas", all_lines, teste)
    if teste:
        print("angulos das retas de referencia:")
        for angulo in angulos_retas_ref:
            print(angulo)

    ################### Detecao objeto ######################################
    pares_pontos = deteccao_retas_objeto(gray, teste)
    if pares_pontos is None:
        return COD_NAO_ENCONTROU_RETAS_OBJ

    ################### Comparacao entre angulos objeto e angulos das retas ######################################
    # variavel para calcular maior diferenca entre os pontos da reta do obj e as retas de ref
    max_diff = -20000
    for idx, par in enumerate(pares_pontos):
        p1, p2 = par
        x1, y1 = p1
        x2, y2 = p2
        m = 0
        if x2 == x1:
            m = np.inf
        else:
            m = (y2 - y1) / (x2 - x1)
        ang = np.arctan(m) * 180 / np.pi # calcula angulo da reta formada pelo objeto
        print(f"{idx + 1}. angulo reta do objeto = {ang}")

        # computa melhor resultado entre o angulo atual (da reta formada pela borda do objeto) e os angulos obtidos pelas linhas de referencia
        for angulo in angulos_retas_ref:
            max_diff = max(max_diff, abs(angulo - ang))

        line_img = img # copia da imagem pura
        cv.line(line_img, p1, p2, colors[idx % len(colors)], 2) # desenha retas passando pelos pontos (objeto -> porta)
        # mostrar_imagem("obj_line_detection", line_img, teste)

    print(f"\nmax diff = {max_diff}\n")
    return max_diff