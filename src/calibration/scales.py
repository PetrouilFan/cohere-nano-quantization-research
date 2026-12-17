"""Activation/weight scale calibration utilities.

Project observations motivating these helpers:
- naive static W8A8 on the original model collapsed because a few SwiGLU activation channels
  carried extreme outliers; exact SwiGLU algebraic folding plus high-percentile clipping
  (p99.99) reduced the simulated Common Voice penalty substantially;
- high-percentile clipping trades a small amount of clipping error on rare outliers for a much
  finer quantization grid on the bulk distribution.
"""
from __future__ import annotations

import numpy as np

EPS = 1e-12


def absmax_scale(x, qmax: int = 127, eps: float = EPS) -> float:
    x = np.asarray(x, dtype=np.float32)
    return float(max(np.max(np.abs(x)) / float(qmax), eps)) if x.size else float(eps)


def percentile_clip_scale(x, qmax: int = 127, percentile: float = 99.99,
                          eps: float = EPS) -> tuple[float, float]:
    """Return (scale, clip_value) using percentile of |x|. Percentile in (0, 100]."""
    if not 0 < percentile <= 100:
        raise ValueError("percentile must be in (0, 100]")
    x = np.abs(np.asarray(x, dtype=np.float32)).reshape(-1)
    if x.size == 0:
        return float(eps), 0.0
    clip = float(np.percentile(x, percentile))
    scale = max(clip / float(qmax), eps)
    return float(scale), clip


def calibrate_activation_scale(samples, qmax: int = 127, percentile: float = 99.99,
                               eps: float = EPS) -> dict:
    """Calibrate one per-tensor scale from an iterable of activation arrays."""
    amax = 0.0
    values = []
    n_elems = 0
    for arr in samples:
        a = np.abs(np.asarray(arr, dtype=np.float32)).reshape(-1)
        if a.size == 0:
            continue
        values.append(a)
        amax = max(amax, float(a.max()))
        n_elems += a.size
    if not values:
        raise ValueError("no activation values supplied")
    allv = np.concatenate(values)
    clip = float(np.percentile(allv, percentile))
    scale = max(clip / float(qmax), eps)
    clipped_fraction = float(np.mean(allv > clip))
    absmax_scale_value = max(amax / float(qmax), eps)
    return {
        "scale": float(scale),
        "clip_value": clip,
        "absmax": float(amax),
        "absmax_scale": float(absmax_scale_value),
        "percentile": float(percentile),
        "clipped_fraction": clipped_fraction,
        "n_elements": int(n_elems),
        "range_reduction_factor": float(absmax_scale_value / scale),
    }


def per_channel_weight_scale(weights, axis: int = 0, qmax: int = 127,
                             eps: float = EPS) -> np.ndarray:
    """Symmetric per-channel scale along ``axis`` (default output channels axis 0)."""
    w = np.asarray(weights, dtype=np.float32)
    amax = np.max(np.abs(w), axis=axis, keepdims=True)
    return np.maximum(amax / float(qmax), eps).astype(np.float32).squeeze(axis)


def scale_error_report(x, scale: float, qmax: int = 127) -> dict:
    """Quantization error statistics for a symmetric scale on tensor x."""
    x = np.asarray(x, dtype=np.float32)
    q = np.clip(np.rint(x / float(scale)), -qmax, qmax)
    dq = q * float(scale)
    err = dq - x
    denom = max(float(np.linalg.norm(x)), EPS)
    return {
        "rel_l2": float(np.linalg.norm(err) / denom),
        "max_abs_error": float(np.max(np.abs(err))) if err.size else 0.0,
        "clipped_fraction": float(np.mean(np.abs(x) > qmax * float(scale))) if x.size else 0.0,
        "n_elements": int(x.size),
    }
