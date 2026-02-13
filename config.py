class Config:
    def __init__(self, params_array):
        # Set attributes dynamically based on the provided params dictionary
        for params in params_array:
            lista = self.lista_ordenada_parametros(params)
            for elemento in lista:
                setattr(self, elemento[0], elemento[1])

    def lista_ordenada_parametros(self, dicionario):
        """
        Ordena os pares chave-valor de um dicionário com base na presença de palavras específicas nas chaves.

        Args:
            dicionario (dict): O dicionário contendo os pares chave-valor a serem ordenados.

        Returns:
            list: Uma lista de tuplas contendo os pares chave-valor ordenados.
                  Os pares cujas chaves contêm as palavras 'auto' ou 'automatic' aparecem primeiro na lista.
                  Os pares restantes são adicionados à lista na ordem original do dicionário.
        """
        
        lista = []
        palavras = ['auto', 'automatic']
        
        # Adiciona os pares cujas chaves contêm 'auto' ou 'automatic' primeiro
        for key, val in dicionario.items():
            if any(palavra in key for palavra in palavras):
                lista.append((key, val))
        
        # Adiciona os pares restantes na ordem original do dicionário
        for key, val in dicionario.items():
            if not any(palavra in key for palavra in palavras):
                lista.append((key, val))
        
        return lista
        
