class Config:
    def __init__(self, params_array):
        # Set attributes dynamically based on the provided params dictionary
        for params in params_array:
            lista = self.lista_ordenada_parametros(params)
            for elemento in lista:
                setattr(self, elemento[0], elemento[1])

    def lista_ordenada_parametros(self, dicionario):
        lista = []
        palavras = ['auto', 'automatic']
        for key, val in dicionario.items():
            if any(palavra in key for palavra in palavras):
                lista.append((key, val))
        for key, val in dicionario.items():
            if not any(palavra in key for palavra in palavras):
                lista.append((key, val))
        return lista
        
