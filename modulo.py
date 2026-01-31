import cv2
import threading
from extra.extra import run
from helpers.funcoes import show_img
from helpers.instrumentation import DebugRecorder, Profiler, now_id

# ==============================
# Modos de execução
# ==============================
# DOC: salva imagens de documentação (por etapa) para uma iteração pontual
DOC_ENABLED = True
DOC_EVERY_N = 100           # documenta a cada N iterações (quando DOC_ENABLED=True)

# BENCH: mede desempenho por N frames (sem salvar imagens, sem prints por frame)
BENCH_ENABLED = False
BENCH_WARMUP = 10           # descarta os primeiros W frames (aquecimento)
BENCH_N_FRAMES = 300        # frames medidos (após warm-up)

class Modulo:
    def __init__(self, server) -> None:
        self.camera = server.camera
        self.server = server
    
    def start(self):
        # inicia thread para o server
        threading.Thread(target=self.server.run, daemon=True).start()

        # inicia rotina para captura de frame da camera
        self.rotina()        

    def rotina(self):
        iteracao = 1

        # Estado do benchmark
        profiler = Profiler(enabled=BENCH_ENABLED)
        warmup_left = BENCH_WARMUP
        measured = 0

        # Um run_id único por execução (pasta doc/<run_id>/)
        run_id = now_id()

        while True:
            self.camera_update_routine()  # checa e faz updates se existirem
            res, image = self.get_camera_frame()  # captura frame

            if not res:
                if not BENCH_ENABLED:
                    print("nao foi possivel capturar o frame")
                continue

            # =========================
            # MODO BENCHMARK
            # =========================
            if BENCH_ENABLED:
                # Warm-up (não registra tempos)
                if warmup_left > 0:
                    run(image, doc=False, profiler=Profiler(enabled=False), verbose=False)
                    warmup_left -= 1
                else:
                    run(image, doc=False, profiler=profiler, verbose=False)
                    measured += 1
                    if measured >= BENCH_N_FRAMES:
                        break
                iteracao += 1
                continue

            # =========================
            # MODO NORMAL / DOC
            # =========================
            key = cv2.waitKey(10)
            if key & 0xFF == ord('q'):
                break

            cv2.imshow("frame", image)
            cv2.imwrite('ultimo_frame.png', image)

            # Documenta só em iterações específicas
            do_doc_now = DOC_ENABLED and (iteracao % DOC_EVERY_N == 0)
            if do_doc_now:
                recorder = DebugRecorder(enabled=True, root_dir='doc', run_id=run_id, prefix=f"it{iteracao}_")
                imagem_deteccao = run(image, doc=True, recorder=recorder, profiler=Profiler(enabled=False), verbose=True)
            else:
                imagem_deteccao = run(image, doc=False, profiler=Profiler(enabled=False), verbose=True)

            # Protege contra retornos numéricos (códigos)
            if isinstance(imagem_deteccao, int):
                print(f"Iteração {iteracao}: algoritmo retornou código {imagem_deteccao}")
            else:
                cv2.imshow("imagem_deteccao", imagem_deteccao)

            print(f"Iteração: {iteracao}")
            iteracao += 1

        # Ao final do benchmark, salva relatório
        if BENCH_ENABLED:
            out_path = f"doc/bench_{run_id}.json"
            profiler.save_json(out_path)
            print(f"Benchmark finalizado. Resultados em: {out_path}")
    
    def camera_update_routine(self):
        if self.camera.check_update():
            sucesso = self.camera.execute_update()
            if sucesso:
                print(f"Update do parametro \"{sucesso}\" foi executado com sucesso!")
            else:
                print("Ocorreu um erro no update, por favor verificar")

    def get_camera_frame(self):
        if self.camera.isOpened():
            ret, image = self.camera.read()
            if ret:
                return True, image
        return False, None
