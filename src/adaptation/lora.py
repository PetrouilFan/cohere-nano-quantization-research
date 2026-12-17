"""Low-rank adaptation merge helpers.

Two related but distinct operations appear in the project:

1. Standard LoRA merge: ``W_eff = W + (alpha / rank) * B @ A`` for a weight matrix
   ``W`` of shape [out_features, in_features] with A [rank, in_features] and
   B [out_features, rank]. The public v1.0.0 Greek adaptation used encoder rank-8 LoRA,
   alpha 16, merged into FP32 weights before FP16 storage conversion.
2. Merged quantized-code correction (research W8A8): a separately learned rank-4 correction
   is added in floating point, divided by the per-output-channel weight scale to express it
   in integer LSB units, then rounded/clamped back into int8 weight codes. The deployed graph
   has no extra LoRA branch, but the representation is NOT a lossless conversion of the original
   weight codes.
"""
from __future__ import annotations

import numpy as np


def lora_effective_weight(weight, lora_a, lora_b, *, alpha: float | None = None,
                          rank: int | None = None) -> np.ndarray:
    """Return LoRA-merged weight (float32): W + (alpha/rank) * (B @ A)."""
    w = np.asarray(weight, dtype=np.float32)
    a = np.asarray(lora_a, dtype=np.float32)
    b = np.asarray(lora_b, dtype=np.float32)
    if w.ndim != 2 or a.ndim != 2 or b.ndim != 2:
        raise ValueError("weight, lora_a and lora_b must be 2-D")
    out_f, in_f = w.shape
    r = a.shape[0]
    if a.shape != (r, in_f) or b.shape != (out_f, r):
        raise ValueError(f"shape mismatch: W{w.shape}, A{a.shape}, B{b.shape}")
    r = r if rank is None else int(rank)
    scale = 1.0 if alpha is None else float(alpha) / float(r)
    return (w + scale * (b @ a)).astype(np.float32)


def count_lora_params(in_features: int, out_features: int, rank: int) -> int:
    return int(rank * (in_features + out_features))


def merge_rank_correction_into_codes(codes_int8, weight_scale, lora_a, lora_b,
                                     *, rank_scale: float = 1.0) -> tuple[np.ndarray, dict]:
    """Merge a learned rank-r correction into int8 weight codes.

    ``codes_int8`` has shape [out, in]; ``weight_scale`` is per-output-channel float32
    ([out] or [out, 1]) mapping one int8 LSB to the weight unit. ``lora_a`` [r, in] and
    ``lora_b`` [out, r] define the correction delta = rank_scale * (B @ A). The effective
    integer value is ``codes + delta / weight_scale[:, None]``; rounding is ties-to-even and
    clipping is to [-128, 127].
    """
    codes = np.asarray(codes_int8)
    if codes.ndim != 2 or codes.dtype != np.int8:
        raise ValueError("codes_int8 must be a 2-D int8 array [out, in]")
    out_f, in_f = codes.shape
    scale = np.asarray(weight_scale, dtype=np.float32).reshape(-1)
    if scale.size != out_f or np.any(scale <= 0):
        raise ValueError("weight_scale must have one positive value per output row")
    a = np.asarray(lora_a, dtype=np.float32)
    b = np.asarray(lora_b, dtype=np.float32)
    if a.ndim != 2 or b.ndim != 2 or a.shape[1] != in_f or b.shape[0] != out_f or a.shape[0] != b.shape[1]:
        raise ValueError(f"rank correction shape mismatch: codes{codes.shape}, A{a.shape}, B{b.shape}")
    delta_weight = float(rank_scale) * (b @ a)
    delta_lsb = delta_weight / scale[:, None]
    merged_float = codes.astype(np.float32) + delta_lsb
    merged = np.clip(np.rint(merged_float), -128.0, 127.0).astype(np.int8)
    stats = code_change_stats(codes, merged)
    stats["param_count"] = int(a.size + b.size)
    stats["rank"] = int(a.shape[0])
    stats["delta_lsb_max_abs"] = float(np.max(np.abs(delta_lsb)))
    return merged, stats


def code_change_stats(before, after) -> dict:
    a = np.asarray(before)
    b = np.asarray(after)
    if a.shape != b.shape:
        raise ValueError("shape mismatch")
    diff = a.astype(np.int32) - b.astype(np.int32)
    n = int(diff.size)
    changed = int(np.count_nonzero(diff))
    return {
        "codes": n,
        "changed": changed,
        "changed_fraction": changed / n if n else 0.0,
        "code_l1": int(np.sum(np.abs(diff))),
        "max_abs_change": int(np.max(np.abs(diff))) if n else 0,
    }
