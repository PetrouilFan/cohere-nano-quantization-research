#!/usr/bin/env python3
"""Generate public-facing v1.1.0 benchmark figures from verified aggregate records only.

Sources: benchmarks/records.json (inside the staged repository) which is assembled from the
verified v1.0.0 evaluation/benchmarks.json plus authoritative historical records.  No private
paths, audio, transcripts or raw predictions are required.  Each figure states its cohort,
hardware/runtime conditions and limitations explicitly.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve()
if (HERE.parents[1] / "records.json").exists():
    DEFAULT_RECORDS = HERE.parents[1] / "records.json"
    DEFAULT_OUT = HERE.parents[1] / "figures"
elif (HERE.parents[1] / "results/measurements/verified_benchmark_records.json").exists():
    DEFAULT_RECORDS = HERE.parents[1] / "results/measurements/verified_benchmark_records.json"
    DEFAULT_OUT = HERE.parents[1] / "results/figures"
elif (Path.cwd() / "benchmarks/records.json").exists():
    DEFAULT_RECORDS = Path.cwd() / "benchmarks/records.json"
    DEFAULT_OUT = Path.cwd() / "benchmarks/figures"
elif (Path.cwd() / "results/measurements/verified_benchmark_records.json").exists():
    DEFAULT_RECORDS = Path.cwd() / "results/measurements/verified_benchmark_records.json"
    DEFAULT_OUT = Path.cwd() / "results/figures"
else:
    DEFAULT_RECORDS = Path("benchmarks/records.json")
    DEFAULT_OUT = Path("benchmarks/figures")

ACCENT = "#0F6E8C"
ACCENT_MID = "#4C9DB5"
ACCENT_LIGHT = "#A9CFDA"
AMBER = "#B45309"
DARK_BLUE = "#1F4E79"
GREY = "#8A9199"
LIGHT = "#C7CBD1"
DARK = "#1F2937"
RED = "#9B2C2C"

plt.rcParams.update({
    "font.size": 9.3, "font.family": "DejaVu Sans",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#4B5563", "axes.labelcolor": DARK,
    "xtick.color": "#374151", "ytick.color": "#374151",
    "axes.grid": True, "grid.color": "#E5E7EB", "grid.linewidth": 0.6,
    "axes.axisbelow": True, "figure.facecolor": "white",
    "savefig.facecolor": "white", "svg.fonttype": "none",
})


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise SystemExit(msg)


def title_block(fig, title: str, subtitle: str, *, y_sub: float = 0.895) -> None:
    fig.suptitle(title, x=0.012, y=0.992, ha="left", fontsize=13, fontweight="bold", color=DARK)
    fig.text(0.012, y_sub, subtitle, ha="left", fontsize=8.5, color="#4B5563")


def footnote(fig, text: str, *, y: float = 0.018) -> None:
    fig.text(0.012, y, text, ha="left", fontsize=6.9, color="#6B7280", wrap=True)


def save(fig, out_dir: Path, name: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{name}.png", dpi=200, bbox_inches="tight", pad_inches=0.08)
    fig.savefig(out_dir / f"{name}.svg", bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote", out_dir / name)


def pareto(points, tol: float = 1e-9):
    """Non-dominated points for (speed_max, wer_min, key, label), sorted speed descending."""
    pts = sorted(points, key=lambda p: (-p[0], p[1]))
    front, best = [], math.inf
    for p in pts:
        if p[1] < best - tol:
            front.append(p)
            best = p[1]
    return front


# ---------------------------------------------------------------- figure 1
def fig_matched450(records: dict, out: Path) -> None:
    m = records["recognition"]["matched_450"]
    var = records["recognition"]["variants_450"]
    hist = records["historical_match450_reference"]["historical_w8a8_int8"]
    res = records.get("research_evaluations") or {}
    rot = (res.get("matched450_rotated_w8a8_research_derivative") or {})
    rows = [
        ("cohere_2b", "Cohere Transcribe 2B", 100 * m["cohere_2b"]["wer"], "other"),
        ("public_enhanced", "Greek Enhanced Nano", 100 * m["public_enhanced"]["wer"], "std"),
        ("fast_decoder", "Greek Enhanced — FastDecoder", 100 * var["fast_decoder"]["wer"], "fast"),
        ("int4", "Greek Enhanced — ONNX INT4", 100 * var["int4"]["wer"], "int4"),
        ("original_nano", "Original Cohere Nano", 100 * m["original_nano"]["wer"], "other"),
        ("parakeet_greek", "Parakeet Greek — Balanced", 100 * m["parakeet_greek"]["wer"], "other"),
        ("historical_w8a8", "W8A8/INT8 calibrated reference†", 100 * hist["wer"], "ref"),
    ]
    if rot:
        rows.append(("rotated_w8a8", "W8A8 rotated research derivative†", 100 * rot["greek_macro_wer"], "ref"))
    rows.append(("whisper_turbo", "Whisper large-v3-turbo", 100 * m["whisper_turbo"]["wer"], "other"))
    rows.sort(key=lambda r: r[2])
    fig, ax = plt.subplots(figsize=(7.8, 4.05))
    y = np.arange(len(rows))
    vals = [r[2] for r in rows]
    colors = {"std": ACCENT, "fast": ACCENT_MID, "int4": AMBER, "ref": "white", "other": LIGHT}
    for i, (key, label, val, kind) in enumerate(rows):
        hatch = "///" if kind == "ref" else None
        edge = RED if kind == "ref" else "white"
        ax.barh(i, val, color=colors[kind], height=0.64, zorder=3, hatch=hatch,
                edgecolor=edge, linewidth=0.7)
        fw = "bold" if kind in ("std", "fast", "int4") else "normal"
        ax.text(val + 0.18, i, f"{val:.2f}", va="center", ha="left", fontsize=8.8,
                color=DARK, fontweight=fw)
    ax.set_yticks(y)
    ax.set_yticklabels([r[1] for r in rows], fontsize=8.8)
    ax.invert_yaxis()
    ax.set_xlabel("Greek WER (%) — lower is better")
    ax.set_xlim(0, max(vals) * 1.16)
    ax.grid(axis="y", visible=False)
    title_block(
        fig, "Matched 450-clip Greek recognition",
        "150 clips each: VoxForge, Common Voice 17, FLEURS Greek · identical IDs · STOMA excluded · "
        "unweighted 3-domain mean",
    )
    footnote(
        fig,
        "Values from verified v1.0.0 records (Cohere 2B, Enhanced Nano, FastDecoder, INT4, Original Nano, Parakeet, Whisper) "
        "and authoritative research W8A8 evaluations (hatched; not distributed in v1.1.0; excluded because both are worse than "
        "INT4 9.76% on this cohort and the rotated derivative is much slower on desktop CPU). The rotated derivative includes "
        "learned merged rank-4 corrections and deterministic rotation/quantization (not a lossless conversion). FastDecoder/INT4 "
        "are same-weights runtime/quantized variants. Reused historical regression data, not a blind benchmark. Whisper uses a "
        "900-clip short-clip/no-context protocol; only the exact 450-clip intersection is shown.",
        y=0.012,
    )
    fig.subplots_adjust(top=0.80, bottom=0.25, left=0.29, right=0.975)
    save(fig, out, "fig01_matched450_greek_recognition")


# ---------------------------------------------------------------- figure 2
def fig_greek_english_sets(records: dict, out: Path) -> None:
    full = records["recognition"]["full_historical"]
    sets = ["stoma_test", "voxforge_test", "commonvoice_test", "fleurs_test",
            "ls_clean", "ls_other"]
    names = ["STOMA", "VoxForge", "Common Voice", "FLEURS", "LS clean", "LS other"]
    series = [
        ("Original Nano", full["original_nano"], "#B9BEC5"),
        ("Greek Enhanced", full["public_enhanced"], ACCENT),
        ("FastDecoder", full["fast_decoder"], ACCENT_MID),
        ("ONNX INT4", full["int4"], AMBER),
    ]
    fig, ax = plt.subplots(figsize=(8.8, 4.25))
    x = np.arange(len(sets))
    w = 0.80 / len(series)
    ax.axvspan(-0.5, 3.5, color="#F3F7F9", zorder=0)
    ax.axvspan(3.5, 5.5, color="#FAF7F2", zorder=0)
    for j, (label, row, color) in enumerate(series):
        vals = [100 * row["per_set"][s]["wer"] for s in sets]
        pos = x + (j - (len(series) - 1) / 2) * w
        ax.bar(pos, vals, w * 0.92, label=label, color=color, zorder=3)
        for xi, v in zip(pos, vals):
            ax.text(xi, v + 0.12, f"{v:.2f}", ha="center", va="bottom", fontsize=5.9,
                    color=DARK, rotation=90)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=8.4)
    ax.set_ylabel("WER (%) — lower is better")
    ax.set_ylim(0, 15.4)
    ax.text(1.5, 14.85, "Greek sets", ha="center", fontsize=8.4, color=ACCENT, fontweight="bold")
    ax.text(4.5, 14.85, "English sets", ha="center", fontsize=8.4, color=AMBER, fontweight="bold")
    ax.legend(frameon=False, fontsize=7.8, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.005))
    title_block(
        fig, "Per-dataset recognition — Greek and English retention",
        "Full historical cohort: 10,062 clips / 19.04 h · FP32 execution for standard/FastDecoder; "
        "ONNX Runtime CPU for INT4",
    )
    footnote(
        fig,
        "Values in percent WER below each bar. STOMA is in-domain (adaptation/test speakers overlap); "
        "English is retained, not improved (LS-other +0.16 pp). Historical reused regression data; "
        "upstream Cohere training corpus unpublished.",
        y=0.012,
    )
    fig.subplots_adjust(top=0.77, bottom=0.24, left=0.085, right=0.975)
    save(fig, out, "fig02_greek_english_per_set")


# ---------------------------------------------------------------- figure 3
def fig_standard_vs_optimized(records: dict, out: Path) -> None:
    full = records["recognition"]["full_historical"]
    perf = records["performance"]
    storage = records["storage"]
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.55))
    # Panel A: full historical Greek mean
    ax = axes[0]
    labels = ["Original\nNano", "Enhanced\nStandard", "Fast\nDecoder", "ONNX\nINT4"]
    vals = [100 * full["original_nano"]["greek_mean_4_macro"],
            100 * full["public_enhanced"]["greek_mean_4_macro"],
            100 * full["fast_decoder"]["greek_mean_4_macro"],
            100 * full["int4"]["greek_mean_4_macro"]]
    colors = ["#B9BEC5", ACCENT, ACCENT_MID, AMBER]
    bars = ax.bar(np.arange(4), vals, color=colors, width=0.68, zorder=3)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.08, f"{v:.2f}", ha="center", va="bottom", fontsize=7.6, color=DARK)
    ax.set_xticks(np.arange(4)); ax.set_xticklabels(labels, fontsize=7.4)
    ax.set_ylabel("Greek mean WER (%) — lower is better", fontsize=8.0)
    ax.set_ylim(0, 10.8); ax.grid(axis="x", visible=False)
    ax.set_title("Accuracy (full historical, 4 Greek sets)", fontsize=8.6, loc="left", color=DARK)
    # Panel B: relative speed grouped by device
    ax = axes[1]
    g_cpu = perf["cpu"]; g_gpu = perf["gpu"]
    groups = [
        ("GPU\nStandard", g_gpu["public_enhanced"]["relative_speed"], ACCENT),
        ("GPU\nFastDecoder", g_gpu["fast_decoder"]["relative_speed"], ACCENT_MID),
        ("CPU\nStandard", g_cpu["public_enhanced"]["relative_speed"], ACCENT),
        ("CPU\nINT4", g_cpu["int4"]["relative_speed"], AMBER),
    ]
    vals_b = [g[1] for g in groups]
    errs_lo = [g[1] - (g_gpu["fast_decoder"] if False else 0) for g in groups]
    lo = [g_gpu["public_enhanced"]["relative_speed_ci95"][0],
          g_gpu["fast_decoder"]["relative_speed_ci95"][0],
          g_cpu["public_enhanced"]["relative_speed_ci95"][0],
          g_cpu["int4"]["relative_speed_ci95"][0]]
    hi = [g_gpu["public_enhanced"]["relative_speed_ci95"][1],
          g_gpu["fast_decoder"]["relative_speed_ci95"][1],
          g_cpu["public_enhanced"]["relative_speed_ci95"][1],
          g_cpu["int4"]["relative_speed_ci95"][1]]
    ax.bar(np.arange(4), vals_b, color=[g[2] for g in groups], width=0.68, zorder=3)
    ax.errorbar(np.arange(4), vals_b,
                yerr=[np.array(vals_b) - np.array(lo), np.array(hi) - np.array(vals_b)],
                fmt="none", ecolor="#374151", elinewidth=1.0, capsize=2.5, zorder=4)
    for i, v in enumerate(vals_b):
        ax.text(i, v + 0.09, f"{v:.2f}×", ha="center", va="bottom", fontsize=7.5, color=DARK)
    ax.axhline(1.0, color="#6B7280", linestyle=(0, (3, 3)), linewidth=0.8, zorder=2)
    ax.set_xticks(np.arange(4)); ax.set_xticklabels([g[0] for g in groups], fontsize=6.9)
    ax.set_ylabel("Relative speed vs Original Nano (×)", fontsize=8.0)
    ax.set_ylim(0, 2.55); ax.grid(axis="x", visible=False)
    ax.set_title("Speed (40-clip timing cohort, batch 1)", fontsize=8.6, loc="left", color=DARK)
    # Panel C: complete storage
    ax = axes[2]
    names = ["Standard\nroot", "ONNX\nINT4"]
    sizes_mb = [storage["standard_complete_bytes"] / 1e6, storage["int4_complete_bytes"] / 1e6]
    ax.bar(np.arange(2), sizes_mb, color=[ACCENT, AMBER], width=0.60, zorder=3)
    for i, v in enumerate(sizes_mb):
        ax.text(i, v + 18, f"{v:.1f} MB", ha="center", va="bottom", fontsize=7.8, color=DARK)
    ax.text(0.5, max(sizes_mb) * 0.77, "−46.7%\n(not 4×)", ha="center", va="center",
            fontsize=7.8, color=DARK, fontweight="bold")
    ax.set_xticks(np.arange(2)); ax.set_xticklabels(names, fontsize=7.6)
    ax.set_ylabel("Complete required bytes (MB)", fontsize=8.0)
    ax.set_ylim(0, max(sizes_mb) * 1.22); ax.grid(axis="x", visible=False)
    ax.set_title("Storage (complete download set)", fontsize=8.6, loc="left", color=DARK)
    title_block(
        fig, "Standard vs optimized representations",
        "Hello",
        y_sub=0.925,
    )
    # Replace subtitle cleanly with conditions
    for t in fig.texts[1:]:
        t.remove()
    fig.text(0.012, 0.905,
             "Measured v1.0.0 artifacts: full historical 10,062 clips · 40-clip timing cohort (Ryzen 7 3700X, GTX 1080 Ti) · "
             "storage complete download sets", ha="left", fontsize=8.0, color="#4B5563")
    fig.text(0.012, 0.012,
             "FastDecoder/INT4 are same-weights optimizations, not new models. GPU speed from CUDA, CPU speed from ONNX Runtime; ratios never mixed. "
             "Timing: 2 warmups + 3 repetitions, batch 1, audio load excluded; hardware/runtime specific. Storage includes processor/tokenizer/decoder/cache.",
             ha="left", fontsize=6.6, color="#6B7280")
    fig.subplots_adjust(top=0.76, bottom=0.25, left=0.075, right=0.98, wspace=0.36)
    save(fig, out, "fig03_standard_vs_optimized")


# ---------------------------------------------------------------- figure 4
def fig_accuracy_storage(records: dict, out: Path) -> None:
    m = records["recognition"]["matched_450"]
    var = records["recognition"]["variants_450"]
    storage = records["storage"]
    pts = [
        ("Greek Enhanced Nano", storage["standard_complete_bytes"] / 1e6, 100 * m["public_enhanced"]["wer"], ACCENT, "o"),
        ("FastDecoder", storage["standard_complete_bytes"] / 1e6, 100 * var["fast_decoder"]["wer"], ACCENT_MID, "D"),
        ("ONNX INT4", storage["int4_complete_bytes"] / 1e6, 100 * var["int4"]["wer"], AMBER, "s"),
    ]
    fig, ax = plt.subplots(figsize=(6.6, 3.75))
    for name, x, y, color, marker in pts:
        ax.scatter([x], [y], s=85, color=color, marker=marker, zorder=4, edgecolor="white", linewidth=0.8)
    ax.annotate("Greek Enhanced Nano / FastDecoder\n915.6 MB, 9.32%",
                (pts[0][1], pts[0][2]), xytext=(610, 9.42), fontsize=7.9, color=DARK,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", linewidth=0.6))
    ax.annotate("ONNX INT4\n487.8 MB, 9.76%",
                (pts[2][1], pts[2][2]), xytext=(545, 9.70), fontsize=7.9, color=DARK,
                arrowprops=dict(arrowstyle="-", color="#9CA3AF", linewidth=0.6))
    ax.axhline(100 * m["public_enhanced"]["wer"], color=ACCENT, linewidth=0.8, linestyle=(0, (3, 3)), alpha=0.6)
    ax.annotate("", xy=(487.8, 9.32), xytext=(487.8, 9.76),
                arrowprops=dict(arrowstyle="<->", color="#6B7280", linewidth=0.8))
    ax.text(500, 9.54, "+0.44 pp", fontsize=7.6, color=DARK, va="center")
    ax.set_xlabel("Complete required download size (MB) — lower is better")
    ax.set_ylabel("Matched 450 Greek WER (%) — lower is better")
    ax.set_xlim(400, 1010); ax.set_ylim(9.18, 9.95)
    title_block(fig, "Accuracy vs storage — matched 450-clip Greek cohort",
                "Identical 450 clips across representations; standard and FastDecoder share the same 915.6 MB root checkpoint",
                y_sub=0.895)
    footnote(fig,
             "Complete sizes include weights, processor/tokenizer, decoder and cache. INT4 is 46.7% smaller than standard, not 4× smaller. "
             "Matched450 duration corrected to 1.0524 h in v1.1.0 docs. Historical reused regression data; not a blind benchmark.",
             y=0.012)
    fig.subplots_adjust(top=0.76, bottom=0.23, left=0.125, right=0.97)
    save(fig, out, "fig04_accuracy_vs_storage")


# ---------------------------------------------------------------- figure 5
def fig_accuracy_speed(records: dict, out: Path) -> None:
    m = records["recognition"]["matched_450"]
    var = records["recognition"]["variants_450"]
    perf = records["performance"]
    cpu_rec = perf["cpu_recognition"]
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.95), sharey=False)
    # CPU panel
    ax = axes[0]
    cpu_pts = [
        ("original_nano", "Original Nano", perf["cpu"]["original_nano"]["relative_speed"],
         100 * cpu_rec["original_nano"]["wer"], "#6B7280", "o"),
        ("public_enhanced", "Greek Enhanced", perf["cpu"]["public_enhanced"]["relative_speed"],
         100 * cpu_rec["public_enhanced"]["wer"], ACCENT, "o"),
        ("int4", "ONNX INT4", perf["cpu"]["int4"]["relative_speed"],
         100 * cpu_rec["int4"]["wer"], AMBER, "s"),
        ("parakeet_greek", "Parakeet Greek\n(CPU INT8)", perf["cpu"]["parakeet_greek"]["relative_speed"],
         100 * cpu_rec["parakeet_greek"]["wer"], GREY, "^"),
    ]
    for key, label, x, y, color, marker in cpu_pts:
        ax.scatter([x], [y], s=62, color=color, marker=marker, zorder=4, edgecolor="white", linewidth=0.7)
    front = pareto([(p[2], p[3], p[0], p[1]) for p in cpu_pts])
    ax.plot([f[0] for f in front], [f[1] for f in front], color="#9CA3AF", linewidth=1.0,
            linestyle=(0, (4, 3)), zorder=2)
    offsets = {
        "original_nano": (0.76, 10.78), "public_enhanced": (0.76, 8.98),
        "int4": (1.82, 10.18), "parakeet_greek": (2.16, 15.05),
    }
    for key, label, x, y, color, marker in cpu_pts:
        lx, ly = offsets[key]
        ax.annotate(label, (x, y), xytext=(lx, ly), textcoords="data", fontsize=7.5,
                    color=DARK, ha="left", va="center",
                    arrowprops=dict(arrowstyle="-", color="#9CA3AF", linewidth=0.55, shrinkA=2, shrinkB=3))
    ax.set_xlim(0.50, 2.98); ax.set_ylim(8.25, 16.15)
    ax.set_xlabel("Relative CPU speed (×, higher is better)", fontsize=8.3)
    ax.set_ylabel("Matched450 Greek WER (%), lower is better", fontsize=8.3)
    ax.set_title("CPU — runtime-matched recognition", fontsize=8.8, loc="left", color=DARK)
    # GPU panel
    ax = axes[1]
    gpu_pts = [
        ("whisper_turbo", "Whisper large-v3-turbo", perf["gpu"]["whisper_turbo"]["relative_speed"],
         100 * m["whisper_turbo"]["wer"], GREY, "o"),
        ("cohere_2b", "Cohere 2B", perf["gpu"]["cohere_2b"]["relative_speed"],
         100 * m["cohere_2b"]["wer"], DARK_BLUE, "o"),
        ("original_nano", "Original Nano", perf["gpu"]["original_nano"]["relative_speed"],
         100 * m["original_nano"]["wer"], "#6B7280", "o"),
        ("public_enhanced", "Greek Enhanced", perf["gpu"]["public_enhanced"]["relative_speed"],
         100 * m["public_enhanced"]["wer"], ACCENT, "o"),
        ("fast_decoder", "FastDecoder", perf["gpu"]["fast_decoder"]["relative_speed"],
         100 * var["fast_decoder"]["wer"], ACCENT_MID, "D"),
        ("parakeet_greek", "Parakeet Greek", perf["gpu"]["parakeet_greek"]["relative_speed"],
         100 * m["parakeet_greek"]["wer"], GREY, "^"),
    ]
    for key, label, x, y, color, marker in gpu_pts:
        ax.scatter([x], [y], s=62, color=color, marker=marker, zorder=4, edgecolor="white", linewidth=0.7)
    front_g = pareto([(p[2], p[3], p[0], p[1]) for p in gpu_pts])
    ax.plot([f[0] for f in front_g], [f[1] for f in front_g], color="#9CA3AF", linewidth=1.0,
            linestyle=(0, (4, 3)), zorder=2)
    goff = {
        "whisper_turbo": (0.10, 16.95), "cohere_2b": (0.50, 5.55), "original_nano": (0.62, 10.95),
        "public_enhanced": (1.12, 8.65), "fast_decoder": (1.48, 10.10), "parakeet_greek": (2.12, 10.85),
    }
    for key, label, x, y, color, marker in gpu_pts:
        lx, ly = goff[key]
        ax.annotate(label, (x, y), xytext=(lx, ly), textcoords="data", fontsize=7.5,
                    color=DARK, ha="left", va="center",
                    arrowprops=dict(arrowstyle="-", color="#9CA3AF", linewidth=0.55, shrinkA=2, shrinkB=3))
    ax.set_xlim(0.0, 2.95); ax.set_ylim(5.2, 17.4)
    ax.set_xlabel("Relative GPU speed (×, higher is better)", fontsize=8.3)
    ax.set_title("GPU — matched recognition (40-clip timing)", fontsize=8.8, loc="left", color=DARK)
    title_block(fig, "Accuracy–speed trade-offs",
                "Matched 450-clip Greek cohort · CPU points use CPU-runtime recognition · 40-clip timing cohort, batch 1, 3 repetitions",
                y_sub=0.895)
    footnote(fig,
             "Dashed lines connect non-dominated measured configurations (not a model of attainable performance). Cohere 2B and Whisper are omitted from the CPU "
             "scatter because their matched recognition was measured on a different runtime. Hardware: AMD Ryzen 7 3700X + NVIDIA GTX 1080 Ti; "
             "PyTorch 2.9.1+cu126, Transformers 5.27.0, ONNX Runtime 1.32.0; ratios are workstation-specific.",
             y=0.012)
    fig.subplots_adjust(top=0.79, bottom=0.25, left=0.075, right=0.98, wspace=0.26)
    save(fig, out, "fig05_accuracy_vs_speed")


# ---------------------------------------------------------------- figure 6
def fig_memory(records: dict, out: Path) -> None:
    p = records["performance"]
    cpu = p["cpu"]
    gpu = p["gpu"]
    cpu_names = [("original_nano", "Original Nano"), ("public_enhanced", "Greek Enhanced"),
                 ("int4", "ONNX INT4"), ("parakeet_greek", "Parakeet Greek"),
                 ("cohere_2b", "Cohere 2B"), ("whisper_turbo", "Whisper Turbo")]
    cpu_vals = [cpu[k]["peak_rss_mb"] for k, _ in cpu_names]
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 3.9))
    ax = axes[0]
    y = np.arange(len(cpu_names))
    colors = [ACCENT if k == "public_enhanced" else AMBER if k == "int4" else "#B9BEC5" for k, _ in cpu_names]
    ax.barh(y, cpu_vals, color=colors, height=0.64, zorder=3)
    ax.invert_yaxis()
    for i, v in enumerate(cpu_vals):
        ax.text(v + 140, i, f"{v:,.0f}", va="center", fontsize=7.7, color=DARK)
    ax.set_yticks(y); ax.set_yticklabels([n for _, n in cpu_names], fontsize=7.8)
    ax.set_xlabel("Peak process RSS (MB)", fontsize=8.3); ax.set_xlim(0, max(cpu_vals) * 1.16)
    ax.grid(axis="y", visible=False)
    ax.set_title("CPU peak RSS", fontsize=8.8, loc="left", color=DARK)
    ax = axes[1]
    gpu_names = [("original_nano", "Original Nano"), ("public_enhanced", "Greek Enhanced"),
                 ("fast_decoder", "FastDecoder"), ("parakeet_greek", "Parakeet Greek"),
                 ("cohere_2b", "Cohere 2B"), ("whisper_turbo", "Whisper Turbo")]
    y = np.arange(len(gpu_names)); h = 0.37
    rss = [gpu[k]["peak_rss_mb"] for k, _ in gpu_names]
    vram = [gpu[k]["peak_vram_allocated_mb"] for k, _ in gpu_names]
    ax.barh(y - h / 2, rss, h, label="Peak RSS (host RAM)", color=ACCENT, zorder=3)
    ax.barh(y + h / 2, vram, h, label="Peak VRAM", color=AMBER, zorder=3)
    for i in range(len(y)):
        ax.text(rss[i] + 120, y[i] - h / 2, f"{rss[i]:,.0f}", va="center", fontsize=6.8, color=DARK)
        ax.text(vram[i] + 120, y[i] + h / 2, f"{vram[i]:,.0f}", va="center", fontsize=6.8, color=DARK)
    ax.set_yticks(y); ax.set_yticklabels([n for _, n in gpu_names], fontsize=7.8)
    ax.invert_yaxis()
    ax.set_xlabel("Memory (MB)", fontsize=8.3); ax.set_xlim(0, max(rss) * 1.22)
    ax.legend(frameon=False, fontsize=7.3, loc="lower right")
    ax.grid(axis="y", visible=False)
    ax.set_title("GPU peak RSS and VRAM", fontsize=8.8, loc="left", color=DARK)
    title_block(fig, "Peak process memory — 40-clip timing cohort",
                "Batch 1, one model per process, CPU = ONNX Runtime / PyTorch CPU paths; GPU = PyTorch CUDA (GTX 1080 Ti 11 GB)",
                y_sub=0.895)
    footnote(fig,
             "Memory is peak process RSS / device VRAM measured during timing runs, including Python and runtime overhead. It is not file size and varies with "
             "runtime, allocator and audio length; CPU and GPU columns are separate devices.",
             y=0.012)
    fig.subplots_adjust(top=0.79, bottom=0.22, left=0.105, right=0.98, wspace=0.34)
    save(fig, out, "fig06_memory")


# ---------------------------------------------------------------- figure 7
def fig_quantization(records: dict, out: Path) -> None:
    prec = records["precision"]["configs"]
    full = records["recognition"]["full_historical"]
    m = records["recognition"]["matched_450"]
    var = records["recognition"]["variants_450"]
    storage = records["storage"]
    fig, axes = plt.subplots(1, 3, figsize=(10.0, 3.6))
    # Panel A: precision delta vs FP32
    ax = axes[0]
    order = ["p_fp16store_fp32", "p_bf16store_fp32", "p_fp16_native", "p_bf16_native"]
    labels = ["FP16 store\nFP32 exec\n(public)", "BF16 store\nFP32 exec", "FP16 store\nFP16 exec", "BF16 store\nBF16 exec"]
    deltas = [prec[k]["delta_pp"] for k in order]
    exact = [prec[k]["token_agreement"]["identical"] for k in order]
    ax.barh(np.arange(len(order)), deltas, color=[ACCENT, "#B9BEC5", ACCENT_MID, "#B9BEC5"], height=0.58, zorder=3)
    for i, (d, ex) in enumerate(zip(deltas, exact)):
        ax.text(max(d, 0) + 0.0012, i, f"{d:+.3f} pp · {ex}/900 exact", va="center", fontsize=7.1, color=DARK)
    ax.set_yticks(np.arange(len(order))); ax.set_yticklabels(labels, fontsize=7.1)
    ax.invert_yaxis(); ax.set_xlim(0, 0.031)
    ax.set_xlabel("Δ Greek WER vs FP32 (pp)", fontsize=8.1)
    ax.grid(axis="y", visible=False)
    ax.set_title("Precision experiment (900 clips)", fontsize=8.6, loc="left", color=DARK)
    # Panel B: INT4 accuracy penalty across cohorts
    ax = axes[1]
    cohorts = ["Full historical\nGreek mean", "Full historical\nno-STOMA", "Matched 450\nGreek mean"]
    std = [100 * full["public_enhanced"]["greek_mean_4_macro"],
           100 * full["public_enhanced"]["greek_no_stoma_macro"],
           100 * m["public_enhanced"]["wer"]]
    int4 = [100 * full["int4"]["greek_mean_4_macro"],
            100 * full["int4"]["greek_no_stoma_macro"],
            100 * var["int4"]["wer"]]
    x = np.arange(3); w = 0.36
    ax.bar(x - w / 2, std, w, label="Standard", color=ACCENT, zorder=3)
    ax.bar(x + w / 2, int4, w, label="ONNX INT4", color=AMBER, zorder=3)
    for i in range(3):
        ax.text(x[i] - w / 2, std[i] + 0.10, f"{std[i]:.2f}", ha="center", fontsize=6.7, color=DARK)
        ax.text(x[i] + w / 2, int4[i] + 0.10, f"{int4[i]:.2f}", ha="center", fontsize=6.7, color=DARK)
        ax.text(x[i], max(std[i], int4[i]) + 0.78, f"+{int4[i]-std[i]:.2f} pp", ha="center", fontsize=7.0, color=AMBER, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(cohorts, fontsize=6.9)
    ax.set_ylabel("Greek WER (%)", fontsize=8.1); ax.set_ylim(0, 12.6)
    ax.legend(frameon=False, fontsize=7.2, loc="upper left")
    ax.grid(axis="x", visible=False)
    ax.set_title("INT4 accuracy trade-off (by cohort)", fontsize=8.6, loc="left", color=DARK)
    # Panel C: storage
    ax = axes[2]
    sizes = [storage["standard_complete_bytes"] / 1e6, storage["int4_complete_bytes"] / 1e6]
    ax.bar([0, 1], sizes, color=[ACCENT, AMBER], width=0.58, zorder=3)
    for i, v in enumerate(sizes):
        ax.text(i, v + 18, f"{v:.1f} MB", ha="center", fontsize=7.8, color=DARK)
    ax.text(0.5, max(sizes) * 0.72, "46.7%\nsmaller\n(not 4×)", ha="center", va="center", fontsize=7.6, color=DARK, fontweight="bold")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Standard\n(FP16 storage)", "ONNX INT4\n(4-bit weights)"], fontsize=7.2)
    ax.set_ylabel("Complete download (MB)", fontsize=8.1); ax.set_ylim(0, max(sizes) * 1.24)
    ax.grid(axis="x", visible=False)
    ax.set_title("Complete representation size", fontsize=8.6, loc="left", color=DARK)
    title_block(fig, "Quantization and precision trade-offs",
                "FP16 storage/FP32 execution is reduced-precision storage (lossy conversion, no WER change on 900 clips); INT4 is a separate quantized representation",
                y_sub=0.905)
    for t in fig.texts[1:]:
        if t.get_text() == "FP16 storage/FP32 execution is reduced-precision storage (lossy conversion, no WER change on 900 clips); INT4 is a separate quantized representation":
            t.set_position((0.012, 0.892))
    footnote(fig,
             "Precision panel: 900-clip cohort, deltas vs FP32 reference. INT4 panel: full historical sets (10,062 clips) and matched450 (450 clips); cohorts are not mixed in a single "
             "comparison. INT4 activations and non-MatMul operators remain floating point; timestamps unavailable. Historical reused regression data.",
             y=0.012)
    fig.subplots_adjust(top=0.74, bottom=0.27, left=0.075, right=0.985, wspace=0.34)
    save(fig, out, "fig07_quantization_tradeoffs")


# ---------------------------------------------------------------- figure 8
def fig_multilingual(records: dict, out: Path) -> None:
    m = records.get("multilingual")
    require(bool(m and m.get("languages")), "missing multilingual retention data")
    rows = [(k, v) for k, v in m["languages"].items() if v.get("delta_pp") is not None]
    rows.sort(key=lambda kv: kv[1]["delta_pp"])
    labels = [v["name"] for _, v in rows]
    vals = [v["delta_pp"] for _, v in rows]
    cis = []
    for _, v in rows:
        ci = (v.get("bootstrap") or {}).get("delta_ci95_pp")
        cis.append((abs(v["delta_pp"] - ci[0]), abs(ci[1] - v["delta_pp"])) if ci else (0, 0))
    fig, ax = plt.subplots(figsize=(7.2, 4.1))
    y = np.arange(len(rows))
    colors = [AMBER if v > 0 else ACCENT for v in vals]
    ax.barh(y, vals, color=colors, height=0.62, zorder=3)
    ax.errorbar(vals, y, xerr=np.array(cis).T, fmt="none", ecolor="#374151", elinewidth=1.0,
                capsize=2.5, zorder=4)
    ax.axvline(0, color=DARK, linewidth=0.9, zorder=2)
    ax.invert_yaxis()
    lim = max(max(abs(v) + max(c) for v, c in zip(vals, cis)) + 0.65, 1.4)
    for i, v in enumerate(vals):
        ax.text(lim - 0.06 if v >= 0 else -lim + 0.06, i, f"{v:+.2f}", va="center",
                ha="right" if v >= 0 else "left", fontsize=7.4, color=DARK)
    ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=8.0)
    ax.set_xlabel("Δ WER or CER vs Original Nano (pp); negative = improvement", fontsize=8.2)
    ax.set_xlim(-lim, lim); ax.grid(axis="y", visible=False)
    title_block(fig, "Multilingual retention",
                "FLEURS test, 150 utterances per language; language-aware scoring (WER; CER for Chinese/Japanese)",
                y_sub=0.895)
    footnote(fig,
             f"Mean change excluding Greek and English: {m['summary']['mean_delta_pp_excluding_el_en']:+.2f} pp (no evaluated language worse by >1 pp). "
             "Bars are point estimates; whiskers are 95% paired bootstrap intervals. Greek/English are in-domain for adaptation; reused historical data.",
             y=0.012)
    fig.subplots_adjust(top=0.80, bottom=0.20, left=0.19, right=0.975)
    save(fig, out, "fig08_multilingual_retention")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", type=Path, default=DEFAULT_RECORDS)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    records = json.loads(args.records.read_text(encoding="utf-8"))
    require(records.get("schema_version") == 2, "unexpected records schema")
    require(records["recognition"]["matched_450"]["public_enhanced"]["n"] == 450, "bad matched cohort")
    fig_matched450(records, args.out_dir)
    fig_greek_english_sets(records, args.out_dir)
    fig_standard_vs_optimized(records, args.out_dir)
    fig_accuracy_storage(records, args.out_dir)
    fig_accuracy_speed(records, args.out_dir)
    fig_memory(records, args.out_dir)
    fig_quantization(records, args.out_dir)
    fig_multilingual(records, args.out_dir)


if __name__ == "__main__":
    main()
