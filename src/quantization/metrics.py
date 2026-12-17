"""Numerical comparison metrics for quantized tensors and code streams."""
from __future__ import annotations

import numpy as np


def rel_l2(a, b, eps: float = 1e-12) -> float:
    a = np.asarray(a, dtype=np.float64).ravel()
    b = np.asarray(b, dtype=np.float64).ravel()
    if a.shape != b.shape:
        raise ValueError(f"shape mismatch: {a.shape} vs {b.shape}")
    return float(np.linalg.norm(a - b) / max(np.linalg.norm(b), eps))


def cosine_similarity(a, b, eps: float = 1e-12) -> float:
    a = np.asarray(a, dtype=np.float64).ravel()
    b = np.asarray(b, dtype=np.float64).ravel()
    return float(a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), eps))


def code_agreement_summary(a, b, zero_point: int = 128) -> dict:
    """Agreement between integer code tensors plus centered (offset-removed) error."""
    a = np.asarray(a)
    b = np.asarray(b)
    if a.shape != b.shape:
        raise ValueError(f"shape mismatch: {a.shape} vs {b.shape}")
    d = a.astype(np.int32) - b.astype(np.int32)
    n = int(d.size)
    ac = a.astype(np.float32) - zero_point
    bc = b.astype(np.float32) - zero_point
    return {
        "n": n,
        "exact": int(np.sum(d == 0)),
        "exact_fraction": float(np.mean(d == 0)) if n else None,
        "within_1_fraction": float(np.mean(np.abs(d) <= 1)) if n else None,
        "within_2_fraction": float(np.mean(np.abs(d) <= 2)) if n else None,
        "mae_codes": float(np.mean(np.abs(d))) if n else None,
        "max_abs_codes": int(np.max(np.abs(d))) if n else 0,
        "centered_rel_l2": rel_l2(ac, bc),
    }


def centered_rel_l2(a, b, zero_point: int = 128, eps: float = 1e-12) -> float:
    a = np.asarray(a, dtype=np.float32) - zero_point
    b = np.asarray(b, dtype=np.float32) - zero_point
    return rel_l2(a, b, eps=eps)
