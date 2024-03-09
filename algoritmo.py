from helpers import algoritmo0 as detecta_retas
class Algoritmo:
    def __init__(self):
        self.ultimo_resultado = -2

    def run(self, tipo : int, frame):
        if tipo == 0:
            try:
                resultado = self.execute(self.algoritmo0, frame)
                self.ultimo_resultado = resultado
            except Exception as e:
                print(f"Excecao na deteccao da reta (algoritmo{tipo}): {e}")
                self.ultimo_resultado = -2
        elif tipo == 1:
            try:
                resultado = self.execute(self.algoritmo1, frame)
                self.ultimo_resultado = resultado
            except Exception as e:
                print(f"Excecao na deteccao da reta (algoritmo{tipo}): {e}")
                self.ultimo_resultado = -2
        else:
            print(f"Tipo de algoritmo invalido -> chamado tipo de algoritmo {tipo}")
            self.ultimo_resultado = -2
        return self.ultimo_resultado
    
    def execute(self, func, frame):
        try:
            return func(frame)
        except Exception:
            raise
    
    def algoritmo0(self, frame):
        return detecta_retas(frame)
    
    def algoritmo1(self, frame):
        raise Exception("Falha no algoritmo 1")