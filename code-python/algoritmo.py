class Algoritmo:
    def __init__(self):
        self.ultimo_resultado = -2

    def run(self, tipo : int):
        if tipo == 0:
            try:
                resultado = self.execute(self.algoritmo0)
                self.ultimo_resultado = resultado
            except Exception as e:
                print(f"Excecao na deteccao da reta (algoritmo{tipo}): {e}")
                self.ultimo_resultado = -2
        elif tipo == 1:
            try:
                resultado = self.execute(self.algoritmo1)
                self.ultimo_resultado = resultado
            except Exception as e:
                print(f"Excecao na deteccao da reta (algoritmo{self.tipo}): {e}")
                self.ultimo_resultado = -2
        else:
            print(f"Tipo de algoritmo invalido -> chamado tipo de algoritmo {tipo}")
            self.ultimo_resultado = -2
        return self.ultimo_resultado
    
    def execute(self, func):
        try:
            return func()
        except Exception:
            raise
    
    def algoritmo0(self):
        return 5.36
    
    def algoritmo1(self):
        raise Exception("Falha no algoritmo 1")