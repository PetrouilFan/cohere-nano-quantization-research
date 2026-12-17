#!/usr/bin/env python3
"""Representative reproduction workflow: numerical QDQ, rotation and evaluation fixtures.

Runs from an installed package or with PYTHONPATH=src. Requires numpy; the ONNX Runtime QDQ
parity step requires onnx + onnxruntime (extras `onnx`/`test`). Writes a JSON measurement record.
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import numpy as np

from adaptation import merge_rank_correction_into_codes
from distillation import combined_distillation_loss
from evaluation import aggregate_groups, paired_bootstrap_ci
from quantization import code_agreement_summary, quantize_weights_symmetric, rel_l2
from rotation import (
    dense_hadamard, restore_hidden, restore_hidden_dense, rotation_equivalence_error,
)

ROOT = Path(__file__).resolve().parents[1]


def _pkg_version(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def qdq_ort_parity(seed: int = 42) -> dict:
    try:
        import onnx
        import onnxruntime as ort
        from onnx import TensorProto, helper
    except Exception as exc:  # noqa: BLE001
        return {"ran": False, "reason": f"onnx/onnxruntime unavailable: {exc}"}
    from quantization import quantize_uint8

    rng = np.random.default_rng(seed)
    scale = 0.01
    k = np.arange(-30, 30, dtype=np.float32)
    near = np.concatenate([(k + 0.5) * scale + d for d in (-1e-5, 0.0, 1e-5)]).astype(np.float32)
    x = np.concatenate([near, rng.uniform(-2.0, 2.0, size=50000).astype(np.float32)])[None, :]
    zp = np.array(128, dtype=np.uint8)
    sim = quantize_uint8(x, scale, 128)
    node = helper.make_node("QuantizeLinear", ["x", "scale", "zp"], ["y"])
    graph = helper.make_graph(
        [node], "ql",
        [helper.make_tensor_value_info("x", TensorProto.FLOAT, x.shape),
         helper.make_tensor_value_info("scale", TensorProto.FLOAT, []),
         helper.make_tensor_value_info("zp", TensorProto.UINT8, [])],
        [helper.make_tensor_value_info("y", TensorProto.UINT8, x.shape)],
    )
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 19)])
    model.ir_version = 9
    sess = ort.InferenceSession(model.SerializeToString(), providers=["CPUExecutionProvider"])
    out = sess.run(None, {"x": x, "scale": np.array(scale, dtype=np.float32), "zp": zp})[0]
    mismatches = int(np.sum(out != sim))
    return {
        "ran": True,
        "n_values": int(x.size),
        "n_near_threshold": int(near.size),
        "mismatches": mismatches,
        "exact_agreement": float(np.mean(out == sim)),
        "onnxruntime_version": ort.__version__,
        "ok": mismatches == 0,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, default=ROOT / "results/measurements/reproduction_workflow_result.json")
    args = ap.parse_args()

    result = {
        "workflow": "qdq_rotation_quantization_evaluation_fixture",
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "versions": {k: _pkg_version(k) for k in ("numpy", "onnx", "onnxruntime", "cohere-nano-research")},
    }

    # 1. ORT QuantizeLinear parity (boundary-sensitive values)
    qdq = qdq_ort_parity()
    result["qdq_ort_parity"] = qdq
    if qdq.get("ran") and not qdq["ok"]:
        raise SystemExit(f"QDQ parity failed: {qdq}")

    # 2. Rotation equivalence on a linear layer + block FWHT restoration equivalence
    rng = np.random.default_rng(7)
    h = dense_hadamard(256)
    x = rng.standard_normal((4, 256))
    w = rng.standard_normal((256, 16))
    rot_err = rotation_equivalence_error(x, w, h)
    q = rng.integers(0, 256, size=(1, 16, 768), dtype=np.uint8)
    gamma = rng.uniform(-2.0, 2.0, size=768).astype(np.float32)
    fast = restore_hidden(q, 0.04600807651877403, gamma, valid=10)
    dense = restore_hidden_dense(q, 0.04600807651877403, gamma, valid=10)
    result["rotation"] = {
        "linear_layer_equivalence_rel_l2": rot_err["rel_l2"],
        "linear_layer_equivalence_max_abs": rot_err["max_abs"],
        "restore_fast_vs_dense_max_abs": float(np.max(np.abs(fast - dense))),
        "rotation_ok": rot_err["rel_l2"] < 1e-10,
        "restore_ok": float(np.max(np.abs(fast - dense))) < 1e-5,
    }
    if not (result["rotation"]["rotation_ok"] and result["rotation"]["restore_ok"]):
        raise SystemExit(f"rotation fixture failed: {result['rotation']}")

    # 3. Weight quantization + merged rank-4 int8 code correction
    wmat = rng.standard_normal((32, 64)).astype(np.float32)
    codes, scale = quantize_weights_symmetric(wmat, axis=1)
    dq = codes.astype(np.float32) * scale[:, None]
    a = (0.05 * rng.standard_normal((4, 64))).astype(np.float32)
    b = (0.05 * rng.standard_normal((32, 4))).astype(np.float32)
    merged, stats = merge_rank_correction_into_codes(codes, scale, a, b)
    result["quantization"] = {
        "weight_int8_rel_l2": rel_l2(dq, wmat),
        "merged_rank4": stats,
        "changed_any": stats["changed"] > 0,
    }
    if not (rel_l2(dq, wmat) < 0.02 and stats["changed"] > 0):
        raise SystemExit(f"quantization fixture failed: {result['quantization']}")

    # 4. Distillation loss sanity (identical logits -> zero KL)
    logits = rng.standard_normal((3, 5, 16)).astype(np.float32)
    kl_same = combined_distillation_loss(logits, logits, lam_ce=0, lam_hidden=0, lam_cos=0)["kd_kl"]
    result["distillation"] = {"identical_logits_kl": kl_same, "ok": abs(kl_same) < 1e-12}
    if abs(kl_same) > 1e-12:
        raise SystemExit("distillation fixture failed")

    # 5. Metric aggregation fixture: macro vs pooled and Greek-only exclusion
    refs = ["a b c d", "a b", "one two", "x y"]
    hyps = ["a b c x", "a b", "one", "x z"]
    groups = ["voxforge_test", "commonvoice_test", "ls_clean", "fleurs_test"]
    agg = aggregate_groups(refs, hyps, groups)
    boot = paired_bootstrap_ci([10] * 4, [1, 0, 1, 1], [1, 0, 1, 1], groups=groups, n_boot=100, seed=0)
    result["evaluation"] = {
        "pooled_wer": agg["pooled_wer"],
        "macro_wer": agg["macro_wer"],
        "greek_macro_wer": agg["greek_macro_wer"],
        "greek_groups": agg["greek_groups"],
        "identical_bootstrap_delta": boot["delta"],
        "ok": (abs(agg["pooled_wer"] - 0.3) < 1e-12 and "ls_clean" not in agg["greek_groups"]
               and boot["delta"] == 0.0),
    }
    if not result["evaluation"]["ok"]:
        raise SystemExit(f"evaluation fixture failed: {result['evaluation']}")

    result["ok"] = True
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
