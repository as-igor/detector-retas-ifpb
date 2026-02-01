import os
import cv2
import threading
from extra.extra import run
from helpers.funcoes import show_img
from helpers.instrumentation import BenchmarkStats, DebugRecorder, Profiler, ensure_dir, now_id

# ==============================
# Modos de execução
# ==============================
# DOC: salva imagens de documentação (por etapa) para uma iteração pontual
DOC_ENABLED = True
DOC_EVERY_N = 50           # documenta a cada N iterações (quando DOC_ENABLED=True)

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

        # Um run_id para agrupar toda a sessão (pasta doc/<run_id>/...)
        session_id = now_id()

        # Estado “experimental” (opcional, mas útil): ângulo atual para nomear arquivos
        # Você pode editar manualmente antes de cada rodada, ou mudar via outra tecla depois.
        current_angle_label = "0deg"

        profiler_off = Profiler(enabled=False)

        while True:
            self.camera_update_routine()
            res, image = self.get_camera_frame()

            if not res:
                print("nao foi possivel capturar o frame")
                continue

            # UI do modo normal (com doc)
            key = cv2.waitKey(10) & 0xFF

            # Sair
            if key == ord('q'):
                break

            # (Opcional) Teclas para trocar label do ângulo rapidamente
            # 0, 5, 1, 3, 4 -> 0/5/15/30/45
            if key == ord('0'):
                current_angle_label = "0deg"
            elif key == ord('5'):
                current_angle_label = "5deg"
            elif key == ord('1'):
                current_angle_label = "15deg"
            elif key == ord('3'):
                current_angle_label = "30deg"
            elif key == ord('4'):
                current_angle_label = "45deg"

            # =========================
            # TECLA 'b' -> RODA BENCHMARK
            # =========================
            if key == ord('b'):
                # Salvar contexto de quando o benchmark foi disparado
                bench_trigger_iter = iteracao
                bench_id = now_id()

                # Profiler e Stats para esta rodada
                profiler = Profiler(enabled=True)
                stats = BenchmarkStats(meta={
                    "session_id": session_id,
                    "bench_id": bench_id,
                    "trigger_iteration": bench_trigger_iter,
                    "angle_label": current_angle_label,
                    "warmup": BENCH_WARMUP,
                    "N": BENCH_N_FRAMES,
                })

                warmup_left = BENCH_WARMUP
                measured = 0

                # Rodar benchmark: sem doc, sem prints, sem imshow
                while measured < BENCH_N_FRAMES:
                    self.camera_update_routine()
                    ok, frame = self.get_camera_frame()
                    if not ok:
                        continue

                    if warmup_left > 0:
                        run(frame, doc=False, profiler=profiler_off, stats=None, verbose=False)
                        warmup_left -= 1
                    else:
                        run(frame, doc=False, profiler=profiler, stats=stats, verbose=False)
                        measured += 1

                # Salvar resultados (nomeados por ângulo + timestamp)
                # Salvar dentro da sessão: doc/<session_id>/bench/
                bench_dir = os.path.join("doc", session_id, "bench")
                ensure_dir(bench_dir)

                out_time = os.path.join(bench_dir, f"time_bench_{current_angle_label}_{bench_id}.json")
                out_stats = os.path.join(bench_dir, f"stats_bench_{current_angle_label}_{bench_id}.json")

                profiler.save_json(out_time)
                stats.save_json(out_stats)

                print(f"[BENCH] concluído ({current_angle_label}) | frames={BENCH_N_FRAMES} | iter={bench_trigger_iter}")
                print(f"[BENCH] tempos: {out_time}")
                print(f"[BENCH] stats:  {out_stats}")

                # Após benchmark, volta automaticamente ao modo normal/DOC
                # (continua o loop principal)
                continue

            # =========================
            # MODO NORMAL / DOC
            # =========================
            cv2.imshow("frame", image)
            cv2.imwrite('ultimo_frame.png', image)

            # Documenta só em iterações específicas
            do_doc_now = DOC_ENABLED and (iteracao % DOC_EVERY_N == 0)
            if do_doc_now:
                recorder = DebugRecorder(
                    enabled=True,
                    root_dir='doc',
                    run_id=session_id,          # agrupa tudo na mesma pasta
                    prefix=f"it{iteracao}_"     # vira subpasta itXXX/
                )
                imagem_deteccao = run(
                    image,
                    doc=True,
                    recorder=recorder,
                    profiler=profiler_off,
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

            if isinstance(imagem_deteccao, int):
                print(f"Iteração {iteracao}: algoritmo retornou código {imagem_deteccao}")
            else:
                cv2.imshow("imagem_deteccao", imagem_deteccao)

            print(f"Iteração: {iteracao} | angle={current_angle_label}")
            iteracao += 1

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
