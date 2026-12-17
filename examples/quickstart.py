#!/usr/bin/env python3
"""Five-minute CPU-only research quickstart (synthetic deterministic fixture; numpy only).

Run from the repository root or from an extracted source tree:
    python examples/quickstart.py
    python examples/quickstart.py --output /tmp/quickstart_result.json

It exercises: ORT-compatible QDQ quantize/dequantize, Hadamard rotation equivalence, dense vs
FWHT restoration, symmetric int8 weight quantization, merged rank-4 int8 code correction,
macro/pooled/Greek-only metric aggregation, and a cross-check of a published aggregate table.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from adaptation import merge_rank_correction_into_codes  # noqa: E402
from evaluation import aggregate_groups  # noqa: E402
from quantization import (  # noqa: E402
    dequantize_uint8, quantize_uint8, quantize_weights_symmetric, rel_l2,
)
from rotation import (  # noqa: E402
    dense_hadamard, restore_hidden, restore_hidden_dense, rotation_equivalence_error,
)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fixture", type=Path,
                    default=ROOT / "examples/fixtures/quickstart_fixture.json")
    ap.add_argument("--output", type=Path,
                    default=ROOT / "examples/quickstart_result.json")
    args = ap.parse_args()
    fx = json.loads(args.fixture.read_text(encoding="utf-8"))
    rng = np.random.default_rng(int(fx["seed"]))
    result: dict = {"fixture": str(args.fixture.name), "synthetic_only": True}

    # 1. QDQ arithmetic fixture
    q = fx["qdq"]
    x = np.asarray(q["values"], dtype=np.float32)
    codes = quantize_uint8(x, float(q["scale"]), int(q["zero_point"]))
    dq = dequantize_uint8(codes, float(q["scale"]), int(q["zero_point"]))
    qdq_ok = (codes.tolist() == q["expected_codes"]
              and np.allclose(dq, np.asarray(q["expected_dequantized"], dtype=np.float32), atol=1e-6))
    result["qdq"] = {"codes": codes.tolist(), "dequantized": [round(float(v), 6) for v in dq],
                     "ok": bool(qdq_ok)}
    if not qdq_ok:
        raise SystemExit(f"QDQ fixture mismatch: {result['qdq']}")

    # 2. Rotation equivalence on a small linear layer + block restoration
    r = fx["rotation"]
    h_small = dense_hadamard(int(r["n"]))
    xm = rng.standard_normal((3, int(r["n"])))
    w = rng.standard_normal((int(r["n"]), 5))
    rot_err = rotation_equivalence_error(xm, w, h_small)
    h = dense_hadamard(256)
    qhid = rng.integers(0, 256, size=(1, 8, int(r["hidden"])), dtype=np.uint8)
    gamma = rng.uniform(-2.0, 2.0, size=int(r["hidden"])).astype(np.float32)
    fast = restore_hidden(qhid, float(r["out_scale"]), gamma, valid=5)
    dense = restore_hidden_dense(qhid, float(r["out_scale"]), gamma, valid=5)
    restore_max_abs = float(np.max(np.abs(fast - dense)))
    rotation_ok = bool(rot_err["rel_l2"] < 1e-10 and restore_max_abs < 1e-5)
    result["rotation"] = {
        "linear_rel_l2": float(rot_err["rel_l2"]),
        "linear_max_abs": float(rot_err["max_abs"]),
        "restore_fast_vs_dense_max_abs": restore_max_abs,
        "ok": rotation_ok,
    }
    if not rotation_ok:
        raise SystemExit(f"rotation fixture mismatch: {result['rotation']}")

    # 3. Symmetric int8 weights + merged rank-4 correction into int8 codes
    qc = fx["quantization"]
    wmat = rng.standard_normal(tuple(qc["shape"])).astype(np.float32)
    wcodes, wscale = quantize_weights_symmetric(wmat, axis=1)
    wdq = wcodes.astype(np.float32) * wscale[:, None]
    a = (0.04 * rng.standard_normal((int(qc["rank"]), wmat.shape[1]))).astype(np.float32)
    b = (0.04 * rng.standard_normal((wmat.shape[0], int(qc["rank"])))).astype(np.float32)
    merged, stats = merge_rank_correction_into_codes(wcodes, wscale, a, b)
    w_rel = float(rel_l2(wdq, wmat))
    quant_ok = bool(w_rel < float(qc["weight_rel_l2_max"]) and stats["changed"] > 0
                    and merged.dtype == np.int8)
    result["quantization"] = {
        "weight_rel_l2": w_rel,
        "changed_codes": int(stats["changed"]),
        "changed_fraction": float(stats["changed_fraction"]),
        "param_count": int(stats["param_count"]),
        "ok": quant_ok,
    }
    if not quant_ok:
        raise SystemExit(f"quantization fixture mismatch: {result['quantization']}")

    # 4. Metrics aggregation fixture (macro vs pooled; Greek-only macro excludes English)
    m = fx["metrics"]
    agg = aggregate_groups(m["refs"], m["hyps"], m["groups"])
    metrics_ok = bool(abs(agg["pooled_wer"] - float(m["expected_pooled_wer"])) < 1e-12
                      and abs(agg["macro_wer"] - float(m["expected_macro_wer"])) < 1e-12
                      and abs(agg["greek_macro_wer"] - float(m["expected_greek_macro_wer"])) < 1e-12
                      and agg["greek_groups"] == m["expected_greek_groups"])
    result["metrics"] = {
        "pooled_wer": agg["pooled_wer"],
        "macro_wer": agg["macro_wer"],
        "greek_macro_wer": agg["greek_macro_wer"],
        "greek_groups": agg["greek_groups"],
        "ok": metrics_ok,
    }
    if not metrics_ok:
        raise SystemExit(f"metrics fixture mismatch: {result['metrics']}")

    # 5. Cross-check one published aggregate table row
    tc = fx["table_check"]
    table_path = ROOT / tc["file"]
    rows = list(csv.DictReader(table_path.open(encoding="utf-8")))
    row = next(r for r in rows if r["config"] == tc["config"])
    table_ok = bool(abs(float(row["greek_macro_wer_pct"]) - float(tc["expected_greek_macro_wer_pct"])) < 1e-9
                    and abs(float(row["pooled_wer_pct"]) - float(tc["expected_pooled_wer_pct"])) < 1e-9)
    result["published_table"] = {"file": tc["file"], "config": tc["config"],
                                 "greek_macro_wer_pct": float(row["greek_macro_wer_pct"]),
                                 "pooled_wer_pct": float(row["pooled_wer_pct"]),
                                 "ok": table_ok}
    if not table_ok:
        raise SystemExit(f"published table check failed: {result['published_table']}")

    result["ok"] = all(result[k]["ok"] for k in ("qdq", "rotation", "quantization", "metrics", "published_table"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"\nQuickstart OK in {args.output}")


if __name__ == "__main__":
    main()
