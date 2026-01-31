import cv2
import threading
from extra.extra import run
from helpers.funcoes import show_img
from helpers.instrumentation import BenchmarkStats, DebugRecorder, Profiler, now_id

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
        measured = 0  # conta frames efetivamente medidos (após warm-up)

        # Estatísticas de robustez (sucesso/falhas por estágio)
        stats = BenchmarkStats(meta={
            "mode": "benchmark" if BENCH_ENABLED else "normal",
            "warmup": BENCH_WARMUP,
            "N": BENCH_N_FRAMES,
        }) if BENCH_ENABLED else None

        # Um run_id único por execução (pasta doc/<run_id>/ ou arquivos doc/*.json)
        run_id = now_id()

        # Opcional: evitar criar Profiler(enabled=False) a cada loop
        profiler_off = Profiler(enabled=False)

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
                # Warm-up (não registra tempos nem stats)
                if warmup_left > 0:
                    run(image, doc=False, profiler=profiler_off, stats=None, verbose=False)
                    warmup_left -= 1
                else:
                    # Medição: tempo + stats (sem doc, sem prints)
                    run(image, doc=False, profiler=profiler, stats=stats, verbose=False)
                    measured += 1

                    # Para automaticamente quando atingir N frames medidos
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
                recorder = DebugRecorder(
                    enabled=True,
                    root_dir='doc',
                    run_id=run_id,
                    prefix=f"it{iteracao}_"
                )
                imagem_deteccao = run(
                    image,
                    doc=True,
                    recorder=recorder,
                    profiler=profiler_off,   # doc NÃO é para benchmark
                    stats=None,
                    verbose=True
                )
            else:
                imagem_deteccao = run(
                    image,
                    doc=False,
                    profiler=profiler_off,
                    stats=None,
                    verbose=True
                )

            # Protege contra retornos numéricos (códigos)
            if isinstance(imagem_deteccao, int):
                print(f"Iteração {iteracao}: algoritmo retornou código {imagem_deteccao}")
            else:
                cv2.imshow("imagem_deteccao", imagem_deteccao)

            print(f"Iteração: {iteracao}")
            iteracao += 1

        # =========================
        # Finalização do benchmark
        # =========================
        if BENCH_ENABLED:
            # Salva tempos por etapa
            out_path_time = f"doc/bench_{run_id}.json"
            profiler.save_json(out_path_time)

            # Salva robustez (taxas de sucesso/falha)
            out_path_stats = f"doc/bench_stats_{run_id}.json"
            stats.save_json(out_path_stats)

            # Resumo curto (uma vez só, não afeta benchmark)
            resumo = stats.summary()
            print("Benchmark finalizado.")
            print(f"Frames medidos: {measured}")
            print(f"Taxa de sucesso: {resumo['taxa_sucesso_%']:.2f}%")
            print(f"Falha ref: {resumo['taxa_falha_ref_%']:.2f}% | Falha obj: {resumo['taxa_falha_obj_%']:.2f}%")
            print(f"Tempos em: {out_path_time}")
            print(f"Stats em:  {out_path_stats}")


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
