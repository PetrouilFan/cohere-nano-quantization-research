#!/usr/bin/env python3
"""Generate curated CSV result tables from verified aggregate records (no private data)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "results/measurements/verified_benchmark_records.json"
TABLES = ROOT / "results/tables"


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    with open(TABLES / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def main() -> None:
    rec = json.loads(RECORDS.read_text(encoding="utf-8"))
    recog = rec["recognition"]
    m = recog["matched_450"]
    v = recog["variants_450"]
    hist = rec["historical_match450_reference"]["historical_w8a8_int8"]
    rows = []
    labels = {
        "cohere_2b": ("Cohere 2B", "reference-candidate"),
        "public_enhanced": ("Greek Enhanced Nano", "standard"),
        "original_nano": ("Original Cohere Nano", "baseline"),
        "parakeet_greek": ("Parakeet Greek Balanced", "external"),
        "whisper_turbo": ("Whisper large-v3-turbo", "external"),
    }
    for key, (name, kind) in labels.items():
        r = m[key]
        rows.append([key, name, kind, f"{100*r['wer']:.4f}", f"{100*r['pooled_wer']:.4f}", r["n"]])
    for key, name in (("fast_decoder", "Greek Enhanced — FastDecoder"), ("int4", "Greek Enhanced — ONNX INT4")):
        r = v[key]
        rows.append([key, name, "runtime" if key == "fast_decoder" else "quantized", f"{100*r['wer']:.4f}", f"{100*r['pooled_wer']:.4f}", r["n"]])
    rows.append(["historical_w8a8_int8", hist["name"], "historical_not_distributed", f"{100*hist['wer']:.4f}", f"{100*hist['pooled_wer']:.4f}", hist["n"]])
    rot = (rec.get("research_evaluations") or {}).get("matched450_rotated_w8a8_research_derivative")
    if rot:
        rows.append(["research_w8a8_rotated", "Rotated W8A8 research derivative (excluded)",
                     "research_not_distributed", f"{100*rot['greek_macro_wer']:.4f}",
                     f"{100*rot['pooled_wer']:.4f}", rot["n"]])
    write_csv("matched450_recognition.csv",
              ["config", "name", "variant_type", "greek_macro_wer_pct", "pooled_wer_pct", "clips"], rows)

    # Full historical per set
    header = ["config", "stoma_test", "voxforge_test", "commonvoice_test", "fleurs_test",
              "ls_clean", "ls_other", "greek_mean_4_macro", "greek_no_stoma_macro",
              "pooled_greek_4", "n"]
    full = recog["full_historical"]
    rows = []
    for key in ("original_nano", "public_enhanced", "fast_decoder", "int4", "cohere_2b", "whisper_turbo"):
        r = full.get(key)
        if not r:
            continue
        per = r["per_set"]
        rows.append([key] + [f"{100*per[s]['wer']:.4f}" for s in
                             ("stoma_test", "voxforge_test", "commonvoice_test", "fleurs_test", "ls_clean", "ls_other")]
                    + [f"{100*r.get('greek_mean_4_macro', 0):.4f}",
                       f"{100*r.get('greek_no_stoma_macro', 0):.4f}",
                       f"{100*r.get('pooled_greek_4', 0):.4f}", r.get("n")])
    write_csv("full_historical_per_set.csv", header, rows)

    # Performance CPU/GPU
    header = ["device", "config", "relative_speed", "ci95_low", "ci95_high", "rtf", "p50_s", "p95_s",
              "peak_rss_mb", "peak_vram_allocated_mb", "n_clips"]
    rows = []
    for dev in ("cpu", "gpu"):
        for key, r in sorted(rec["performance"][dev].items()):
            rows.append([dev, key, f"{r['relative_speed']:.4f}",
                         f"{r['relative_speed_ci95'][0]:.4f}", f"{r['relative_speed_ci95'][1]:.4f}",
                         f"{r['rtf']:.5f}", f"{r.get('p50_s', 0):.4f}", f"{r.get('p95_s', 0):.4f}",
                         f"{r.get('peak_rss_mb', 0):.2f}",
                         f"{r.get('peak_vram_allocated_mb', '')}", r.get("n_clips")])
    write_csv("performance_cpu_gpu.csv", header, rows)

    # Storage — keep historical measurements, intermediate staging builds and final
    # published artifacts explicitly separate. The canonical final-artifact registry is
    # results/published_artifacts.json; never emit an ambiguous "toolkit_wheel_bytes" row.
    s = rec["storage"]
    published = json.loads((ROOT / "results/published_artifacts.json").read_text(encoding="utf-8"))
    by_id = {a["artifact_id"]: a for a in published["artifacts"]}
    wheel = by_id["published_toolkit_wheel"]
    sdist = by_id["published_toolkit_sdist"]
    hist = rec["artifact_provenance"]["original_benchmark_artifacts"]["public_v1_0_0_toolkit"]["toolkit_wheel"]
    staging = rec["artifact_provenance"]["intermediate_staging_artifacts"]["staging_2026_12_15_toolkit_1_2_0"]

    def mib(n):
        return f"{n / (1024**2):.3f}"

    storage_header = ["artifact", "role", "release_status", "version", "bytes", "MiB",
                      "sha256", "used_for_historical_measurement", "provenance"]
    storage_rows = [
        ["standard_complete_bytes", "standard complete download set", "published", "v1.1.0",
         s["standard_complete_bytes"], mib(s["standard_complete_bytes"]), "",
         "true", "Historical standard-size measurement; immutable model/config/tokenizer files are byte-identical in v1.1.0."],
        ["standard_weights_bytes", "standard checkpoint weights", "published", "v1.1.0",
         s["standard_weights_bytes"], mib(s["standard_weights_bytes"]),
         by_id["standard_model_weights"]["sha256"], "true",
         "model.safetensors bytes unchanged from public v1.0.0 benchmark checkpoint."],
        ["int4_complete_bytes", "ONNX INT4 complete bundle", "published", "v1.1.0",
         s["int4_complete_bytes"], mib(s["int4_complete_bytes"]), "",
         "true", "Historical INT4 size measurement; encoder/decoder/cache graph and external-data bytes unchanged."],
        ["fp32_reference_weights_bytes", "non-distributed FP32 reference weights", "reference_only", "reference",
         s["fp32_reference_weights_bytes"], mib(s["fp32_reference_weights_bytes"]), "",
         "true", "Reference size calculation; not a distributed artifact."],
        ["fp32_reference_complete_bytes", "non-distributed FP32 reference complete set", "reference_only", "reference",
         s["fp32_reference_complete_bytes"], mib(s["fp32_reference_complete_bytes"]), "",
         "true", "Reference size calculation; not a distributed artifact."],
        ["historical_benchmark_toolkit_wheel", "toolkit wheel at original benchmark", "published_v1_0_0_historical",
         "1.1.0", hist["bytes"], mib(hist["bytes"]), hist["sha256"], "true",
         "Original public v1.0.0 toolkit wheel (legacy 1,983,714-byte storage row); superseded by toolkit 1.2.0."],
        ["intermediate_staging_toolkit_wheel", "pre-publication staging wheel", "unpublished_intermediate_staging",
         "1.2.0-staging", staging["toolkit_wheel"]["bytes"], mib(staging["toolkit_wheel"]["bytes"]),
         staging["toolkit_wheel"]["sha256"], "false",
         "Never published; superseded before publication because bundled NOTICE was stale."],
        ["intermediate_staging_toolkit_sdist", "pre-publication staging sdist", "unpublished_intermediate_staging",
         "1.2.0-staging", staging["toolkit_sdist"]["bytes"], mib(staging["toolkit_sdist"]["bytes"]),
         staging["toolkit_sdist"]["sha256"], "false",
         "Never published; superseded before publication because bundled NOTICE was stale."],
        ["published_toolkit_wheel", "final published toolkit wheel", "published", "1.2.0",
         wheel["bytes"], mib(wheel["bytes"]), wheel["sha256"], "false",
         "Final public v1.1.0 wheel; used for toolkit tests/examples, not historical WER/timing measurements."],
        ["published_toolkit_sdist", "final published toolkit sdist", "published", "1.2.0",
         sdist["bytes"], mib(sdist["bytes"]), sdist["sha256"], "false",
         "Final public v1.1.0 sdist; builds a byte-identical wheel; not historical WER/timing measurements."],
    ]
    write_csv("storage.csv", storage_header, storage_rows)

    # Precision
    header = ["config", "name", "greek_mean_4_wer_pct", "delta_pp_vs_fp32",
              "tokens_identical", "tokens_compared"]
    rows = []
    for key, r in rec["precision"]["configs"].items():
        ta = r.get("token_agreement") or {}
        rows.append([key, r["name"], f"{100*r['greek_mean_4']:.4f}", f"{r['delta_pp']:.5f}",
                     ta.get("identical"), ta.get("compared")])
    write_csv("precision_900.csv", header, rows)

    # Multilingual
    header = ["language_code", "language", "metric", "original", "greek_enhanced",
              "delta_pp", "ci95_low_pp", "ci95_high_pp", "n"]
    rows = []
    for code, r in rec["multilingual"]["languages"].items():
        base = r["base"]["wer"] if r["metric"] == "wer" else r["base"]["cer"]
        new = r["new"]["wer"] if r["metric"] == "wer" else r["new"]["cer"]
        ci = (r.get("bootstrap") or {}).get("delta_ci95_pp") or [None, None]
        rows.append([code, r["name"], r["metric"], f"{100*base:.4f}", f"{100*new:.4f}",
                     f"{r['delta_pp']:.4f}",
                     "" if ci[0] is None else f"{ci[0]:.4f}",
                     "" if ci[1] is None else f"{ci[1]:.4f}", r["n"]])
    write_csv("multilingual_retention.csv", header, rows)

    # Historical quantization / candidate summary table
    hist = json.loads((ROOT / "results/measurements/historical_w8a8_hardware.json").read_text())
    exps = hist["experiments"]
    rows = []
    for key in ("e6_q1c_best750_hostmeta", "t4_lora_r4_m05", "p512d_kd5_all_m05"):
        e = exps[key]
        metrics = {}
        if key == "e6_q1c_best750_hostmeta":
            metrics = {"matched450_greek_macro": e["matched450"]["greek_macro_wer"],
                       "matched450_pooled": e["matched450"]["pooled_wer"],
                       "dev200_pooled": e["dev200"]["pooled_wer"]}
        elif key == "t4_lora_r4_m05":
            metrics = {"dev200_pooled": e["dev200"]["pooled_wer"],
                       "dev200_greek_macro": e["dev200"]["greek_macro_wer"],
                       "dev200_cer": e["dev200"]["cer"],
                       "screening80_qnn_wer": e["historical_physical_accelerator_summary"]["full_screening80"]["wer"]}
        else:
            metrics = {"screening80_kd5_pooled": e["cohorts"]["screening_80"]["kd5_pooled"],
                       "confirmation200_kd5_pooled": e["cohorts"]["confirmation_200"]["kd5_pooled"],
                       "dev200_kd5_pooled": e["cohorts"]["dev200"]["kd5_pooled"],
                       "audit192_kd5_pooled": e["cohorts"]["audit_192"]["kd5_pooled"],
                       "combined992_h5_pooled": e["combined_992_corrected"]["h5_pooled_wer"],
                       "combined992_kd5_pooled": e["combined_992_corrected"]["kd5_pooled_wer"]}
        rows.append([key, e["status"], e.get("label", ""), json.dumps(metrics, sort_keys=True)])
    write_csv("historical_quantization_candidates.csv",
              ["experiment_id", "status", "label", "metrics_json"], rows)
    print("wrote tables to", TABLES)


if __name__ == "__main__":
    main()
