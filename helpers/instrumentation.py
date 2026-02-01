from dataclasses import dataclass, field
from datetime import datetime
from time import perf_counter_ns
from dataclasses import dataclass, field
from typing import Any, Dict
import json
import os
import json
import time
import cv2
import numpy as np


def now_id() -> str:
    """Timestamp compacto (YYYYmmdd_HHMMSS) para nomear execuções."""
    return datetime.now().strftime('%Y%m%d_%H%M%S')


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)

def ensure_uint8(img):
    """Converte img (mono/BGR) para uint8 gravável via cv2.imwrite.

    - bool -> {0,255}
    - float -> escala se max<=1, caso contrário clampa em [0,255]
    - int -> clampa em [0,255]
    """
    arr = np.asarray(img)

    if arr.dtype == np.bool_:
        arr = arr.astype(np.uint8) * 255
        return arr

    if arr.dtype == np.uint8:
        return arr

    # Float (0..1) ou (0..255)
    if np.issubdtype(arr.dtype, np.floating):
        finite = arr[np.isfinite(arr)]
        maxv = float(finite.max()) if finite.size else 0.0
        if maxv <= 1.0:
            arr = arr * 255.0
        arr = np.clip(arr, 0.0, 255.0).astype(np.uint8)
        return arr

    # Inteiros
    if np.issubdtype(arr.dtype, np.integer):
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        return arr

    # Fallback
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return arr


def ensure_bgr(img):
    arr = ensure_uint8(img)
    if arr.ndim == 2:
        return cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR)
    return arr


def _safe_name(s: str) -> str:
    return ''.join(c if c.isalnum() or c in ('-', '_') else '_' for c in s)


@dataclass
class DebugRecorder:
    """Salva artefatos do pipeline (imagens, texto) para documentação.

    Use `enabled=False` para praticamente zerar o custo no caminho normal.
    """

    enabled: bool = False
    root_dir: str = 'doc'
    run_id: str | None = None
    prefix: str = ''  # ex.: 'it100_' para diferenciar iterações

    out_dir: str = field(init=False)

    def __post_init__(self):
        if not self.run_id:
            self.run_id = now_id()
        self.out_dir = os.path.join(self.root_dir, self.run_id)
        if self.enabled:
            ensure_dir(self.out_dir)

    def _iter_subdir(self) -> str:
        """
        Deriva uma subpasta de iteração a partir do prefixo.
        Ex.: prefix='it100_' -> subdir='it100'
        Se prefix vazio, não cria subpasta.
        """
        if not self.prefix:
            return ''
        # Remove trailing '_' e sanitiza
        sub = self.prefix.rstrip('_')
        sub = _safe_name(sub)
        return sub

    def _path(self, stage: str, tag: str, ext: str) -> str:
        """
        Monta o caminho final do artefato.

        Estrutura:
          doc/<run_id>/<itX>/<stage>_<tag>.<ext>

        Obs.: `stage` pode conter '/' se você quiser subpastas adicionais.
        """
        # Base: doc/<run_id>[/<itX>]
        base_dir = self.out_dir
        it_sub = self._iter_subdir()
        if it_sub:
            base_dir = os.path.join(base_dir, it_sub)

        # Se o stage vier com subpastas (ex.: "it100/A_algo"), preserva a estrutura
        # mas sanitiza cada parte.
        parts = [p for p in str(stage).split('/') if p]
        safe_parts = [_safe_name(p) for p in parts] if parts else [_safe_name(stage)]

        tag = _safe_name(tag)
        # último elemento vira "nome do arquivo"
        fname = f"{safe_parts[-1]}_{tag}.{ext}"

        # se houver subpastas no stage, usa-as como diretórios
        dir_path = os.path.join(base_dir, *safe_parts[:-1]) if len(safe_parts) > 1 else base_dir
        full_path = os.path.join(dir_path, fname)
        return full_path

    def save_image(self, stage: str, img, tag: str = 'A') -> str | None:
        if not self.enabled:
            return None
        arr = ensure_uint8(img)
        path = self._path(stage, tag, 'png')
        ensure_dir(os.path.dirname(path))
        cv2.imwrite(path, arr)
        return path

    def save_overlay(self, stage: str, base_img, overlay_fn, tag: str = 'B') -> str | None:
        """Salva uma imagem com overlay desenhado por `overlay_fn(img_bgr)`.

        overlay_fn deve desenhar *in-place* e retornar a própria imagem.
        """
        if not self.enabled:
            return None
        img_bgr = ensure_bgr(base_img).copy()
        try:
            overlay_fn(img_bgr)
        except Exception:
            # Se algo falhar (ex.: nenhuma reta), salva apenas a base.
            pass
        return self.save_image(stage, img_bgr, tag=tag)

    def save_text(self, stage: str, text: str, tag: str = 'txt') -> str | None:
        if not self.enabled:
            return None
        path = self._path(stage, tag, 'txt')
        ensure_dir(os.path.dirname(path))
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        return path


class _Timer:
    def __init__(self, profiler, name: str):
        self.profiler = profiler
        self.name = name
        self.t0 = 0

    def __enter__(self):
        self.t0 = perf_counter_ns()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        dt = perf_counter_ns() - self.t0
        self.profiler.add_ns(self.name, dt)
        return False


@dataclass
class Profiler:
    """Coleta tempos (ns) por etapa, com baixo overhead."""

    enabled: bool = True
    samples_ns: dict = field(default_factory=dict)

    def measure(self, name: str):
        if not self.enabled:
            return _Timer(_NoopProfiler(), name)
        return _Timer(self, name)

    def add_ns(self, name: str, ns: int) -> None:
        if not self.enabled:
            return
        self.samples_ns.setdefault(name, []).append(int(ns))

    def summary(self) -> dict:
        """Retorna estatísticas em milissegundos (mean/std/p50/p90/p95, n)."""
        def stats_ms(values_ns: list[int]) -> dict:
            arr = np.asarray(values_ns, dtype=np.float64) / 1e6
            if arr.size == 0:
                return {"n": 0, "mean_ms": 0.0, "std_ms": 0.0, "p50_ms": 0.0, "p90_ms": 0.0, "p95_ms": 0.0}
            return {
                "n": int(arr.size),
                "mean_ms": float(arr.mean()),
                "std_ms": float(arr.std(ddof=1)) if arr.size > 1 else 0.0,
                "p50_ms": float(np.percentile(arr, 50)),
                "p90_ms": float(np.percentile(arr, 90)),
                "p95_ms": float(np.percentile(arr, 95)),
            }

        out = {"steps": {}, "generated_at": datetime.now().isoformat(timespec='seconds')}
        for name, vals in self.samples_ns.items():
            out["steps"][name] = stats_ms(vals)

        # opcional: total por frame se você registrar um step "total"
        return out

    def save_json(self, path: str) -> str:
        ensure_dir(os.path.dirname(path) or '.')
        data = self.summary()
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return path


class _NoopProfiler:
    enabled = False

    def add_ns(self, name: str, ns: int) -> None:
        return

@dataclass
class BenchmarkStats:
    """
    Coleta estatísticas de robustez do pipeline durante o benchmark.

    Objetivo:
    - Medir a "taxa de sucesso" (pipeline completo) e os motivos de encerramento intermediário,
      complementando a avaliação de desempenho (tempo).

    Métricas principais:
    - frames_total: número de frames efetivamente processados pelo pipeline.
    - frames_sucesso: número de frames em que o pipeline atingiu o fim (resultado calculado).
    - falha_ref: número de frames em que não foi possível detectar retas de referência.
    - falha_obj: número de frames em que não foi possível detectar retas do objeto (após ref ok).

    Observações:
    - Os contadores devem ser atualizados SEM prints por frame, para não poluir a medição.
    - Para trabalhos acadêmicos, é recomendável reportar as taxas (percentuais) além dos totais.
    """
    frames_total: int = 0
    frames_sucesso: int = 0
    falha_ref: int = 0
    falha_obj: int = 0

    # Extra: contadores opcionais para enriquecer a análise
    frames_ref_ok: int = 0  # chegou ao ponto pós-referência (isto é, referência foi detectada)
    frames_obj_ok: int = 0  # chegou ao ponto pós-objeto (objeto detectado; antes de cálculo final)

    # Meta-informação útil para rastreabilidade do experimento
    meta: Dict[str, Any] = field(default_factory=dict)

    def mark_ref_fail(self) -> None:
        self.frames_total += 1
        self.falha_ref += 1

    def mark_obj_fail(self) -> None:
        self.frames_total += 1
        self.frames_ref_ok += 1
        self.falha_obj += 1

    def mark_success(self) -> None:
        self.frames_total += 1
        self.frames_ref_ok += 1
        self.frames_obj_ok += 1
        self.frames_sucesso += 1

    def summary(self) -> Dict[str, Any]:
        """
        Retorna um resumo com contagens e percentuais.

        Percentuais são calculados sobre frames_total (quando frames_total > 0).
        """
        total = self.frames_total

        def pct(x: int) -> float:
            return (100.0 * x / total) if total > 0 else 0.0

        return {
            "frames_total": total,
            "frames_sucesso": self.frames_sucesso,
            "falha_ref": self.falha_ref,
            "falha_obj": self.falha_obj,
            "frames_ref_ok": self.frames_ref_ok,
            "frames_obj_ok": self.frames_obj_ok,
            "taxa_sucesso_%": pct(self.frames_sucesso),
            "taxa_falha_ref_%": pct(self.falha_ref),
            "taxa_falha_obj_%": pct(self.falha_obj),
            "taxa_ref_ok_%": pct(self.frames_ref_ok),
            "taxa_obj_ok_%": pct(self.frames_obj_ok),
            "meta": dict(self.meta),
        }

    def save_json(self, filepath: str) -> None:
        """
        Salva o resumo em JSON (uma única escrita ao final do benchmark).
        """
        payload = self.summary()
        payload["generated_at_unix_ns"] = time.time_ns()
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)