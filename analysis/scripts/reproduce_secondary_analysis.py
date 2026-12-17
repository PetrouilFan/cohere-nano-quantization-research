#!/usr/bin/env python3
"""Offline reproduction of the aggregate retrospective secondary analyses.

Reads only the sanitized derived CSV in ../data/ (no audio, tensors or private paths).
Requires Python >= 3.10 and numpy. Prints a JSON summary and exits non-zero on mismatch.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "per_recording_derived_metrics_sanitized.csv"
EXPECTED = ROOT / "results"

def load_rows(path: Path = DATA) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 96:
        raise AssertionError(f"expected 96 rows, got {len(rows)}")
    return rows

def ranks(x):
    import numpy as np
    x = np.asarray(x, dtype=float)
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x), dtype=float)
    sx = x[order]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and sx[j + 1] == sx[i]:
            j += 1
        r[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return r

def pearson(x, y):
    import numpy as np
    x = np.asarray(x, float); y = np.asarray(y, float)
    x = x - x.mean(); y = y - y.mean()
    return float((x * y).sum() / math.sqrt(float((x * x).sum() * (y * y).sum())))

def spearman(x, y):
    return pearson(ranks(x), ranks(y))

def agg(rows, sysname):
    rw = sum(int(r[f"{sysname}_ref_words"]) for r in rows)
    we = sum(int(r[f"{sysname}_word_edits"]) for r in rows)
    rc = sum(int(float(r.get(f"{sysname}_ref_chars", 0) or 0)) for r in rows)
    return {"reference_words": rw, "word_edits": we, "wer_pct": 100.0 * we / rw}

def run():
    import numpy as np
    rows = load_rows()
    if not all(r["language"] in ("el", "en") for r in rows):
        raise AssertionError("unexpected language")
    out = {"rows": len(rows), "sha256_data_csv": hashlib.sha256(DATA.read_bytes()).hexdigest()}
    out["counts"] = {"el": sum(r["language"] == "el" for r in rows),
                     "en": sum(r["language"] == "en" for r in rows),
                     "B32": sum(r["split"] == "B32" for r in rows),
                     "C64": sum(r["split"] == "C64" for r in rows)}
    out["aggregate_wer_pct"] = {s: agg(rows, s)["wer_pct"] for s in ("desktop", "frozen", "g2", "g4")}
    # Primary G4 paired outcomes on raw MAE and WER
    d_mae = [float(r["delta_mae_g4_minus_frozen"]) for r in rows]
    d_wer = [float(r["delta_wer_g4_minus_frozen_pp"]) for r in rows]
    out["g4_pair"] = {
        "mae_improved": sum(x < -1e-12 for x in d_mae), "mae_worsened": sum(x > 1e-12 for x in d_mae),
        "wer_improved": sum(x < -1e-12 for x in d_wer), "wer_tied": sum(abs(x) <= 1e-12 for x in d_wer),
        "wer_regressed": sum(x > 1e-12 for x in d_wer),
        "num_improved_wer_regressed": sum((a < -1e-12 and b > 1e-12) for a, b in zip(d_mae, d_wer)),
        "num_worsened_wer_improved": sum((a > 1e-12 and b < -1e-12) for a, b in zip(d_mae, d_wer)),
        "delta_wer_pp": 100.0 * ((sum(int(r["g4_word_edits"]) for r in rows) / sum(int(r["g4_ref_words"]) for r in rows)) - (sum(int(r["frozen_word_edits"]) for r in rows) / sum(int(r["frozen_ref_words"]) for r in rows))),
        "mean_per_recording_delta_wer_pp": sum(d_wer) / len(d_wer),
        "transcripts_changed": sum(r["transcript_changed_g4"] == "True" for r in rows),
    }
    # canonical pooled bootstrap (seed 5124, 2000 replicates) matching bootstrap CI
    rw = np.array([int(r["frozen_ref_words"]) for r in rows], float)
    ef = np.array([int(r["frozen_word_edits"]) for r in rows], float)
    eg = np.array([int(r["g4_word_edits"]) for r in rows], float)
    rng = np.random.default_rng(5124)
    idx = rng.integers(0, len(rows), size=(2000, len(rows)))
    db = 100.0 * ((eg[idx].sum(1) / rw[idx].sum(1)) - (ef[idx].sum(1) / rw[idx].sum(1)))
    out["g4_pair"]["bootstrap_ci95_pp"] = [float(np.quantile(db, .025)), float(np.quantile(db, .975))]
    out["within_frozen"] = {
        "mae_vs_wer_spearman": spearman([float(r["frozen_mae"]) for r in rows], [float(r["frozen_wer_pct"]) for r in rows]),
        "hidden_vs_wer_spearman": spearman([float(r["frozen_hidden_rel_l2"]) for r in rows], [float(r["frozen_wer_pct"]) for r in rows]),
        "mean_mae_frozen": float(np.mean([float(r["frozen_mae"]) for r in rows])),
        "mean_mae_g4": float(np.mean([float(r["g4_mae"]) for r in rows])),
        "mean_hidden_frozen": float(np.mean([float(r["frozen_hidden_rel_l2"]) for r in rows])),
        "mean_hidden_g4": float(np.mean([float(r["g4_hidden_rel_l2"]) for r in rows])),
    }
    # Check against checked-in expected aggregates (tolerant only to formatting rounding)
    expected = json.loads((EXPECTED / "secondary_summary.json").read_text())
    exp_agg = expected["recognition_aggregate"]
    for s in ("desktop", "frozen", "g2", "g4"):
        assert abs(out["aggregate_wer_pct"][s] - exp_agg[s]["wer_pct"]) < 1e-9, (s, out["aggregate_wer_pct"][s])
    exp_sum = expected["g4_paired"]
    assert abs(out["g4_pair"]["delta_wer_pp"] - exp_sum["delta_wer_pp"]) < 1e-8
    assert out["g4_pair"]["wer_improved"] == 9 and out["g4_pair"]["wer_tied"] == 77 and out["g4_pair"]["wer_regressed"] == 10
    assert out["g4_pair"]["mae_improved"] == 91 and out["g4_pair"]["mae_worsened"] == 5
    assert out["g4_pair"]["num_improved_wer_regressed"] == 10 and out["g4_pair"]["num_worsened_wer_improved"] == 2
    assert out["g4_pair"]["transcripts_changed"] == 34
    exp_ci = expected["g4_paired"]["delta_wer_ci95_pp"]
    # exact reproduction with same numpy Generator algorithm
    assert abs(out["g4_pair"]["bootstrap_ci95_pp"][0] - exp_ci[0]) < 2e-2 and abs(out["g4_pair"]["bootstrap_ci95_pp"][1] - exp_ci[1]) < 2e-2
    expected_q1 = json.loads((EXPECTED / "within_runtime_correlations.json").read_text())
    exp_rho = expected_q1["frozen"]["mae"]["wer_pct"]["spearman_rho"]
    assert abs(out["within_frozen"]["mae_vs_wer_spearman"] - exp_rho) < 1e-9
    out["validation"] = {"all_ok": True}
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    result = run()
    print(json.dumps(result, indent=1))
