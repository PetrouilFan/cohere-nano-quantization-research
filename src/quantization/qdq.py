"""ONNX-Runtime-compatible affine QDQ arithmetic.

Important empirical finding from this project: ONNX Runtime ``QuantizeLinear`` rounds
``round(x / scale)`` **before** adding the integer zero point:

    q = clip(rint(x / s) + zp, qmin, qmax)

The legacy simulator used ``rint(x / s + zp)``. With ``zp = 128`` float32 addition rounds
``x/s`` onto a coarser ULP grid near magnitude 128, producing ~5% flips near thresholds on
deliberately boundary-heavy inputs. The ORT order is used here and checked against ONNX
Runtime ``QuantizeLinear`` in tests/test_quantization.py. ``rint`` matches round-to-nearest,
ties-to-even used by ONNX Runtime.
"""
from __future__ import annotations

import numpy as np

EPS = 1e-12


def _broadcast_scale(scale, ndim: int, axis: int | None) -> np.ndarray:
    s = np.asarray(scale, dtype=np.float32)
    if s.ndim == 0 or s.size == 1:
        return s.reshape(())
    if axis is None:
        axis = 1 if ndim >= 2 else 0
    if axis < 0:
        axis += ndim
    shape = [1] * ndim
    shape[axis] = s.size
    return s.reshape(shape)


def quantize_uint8(x, scale, zero_point: int = 128) -> np.ndarray:
    """Quantize float32 array to uint8 with ORT rounding order and saturation."""
    x = np.asarray(x, dtype=np.float32)
    s = np.asarray(scale, dtype=np.float32)
    if np.any(s <= 0):
        raise ValueError("scale must be strictly positive")
    q = np.clip(np.rint(x / s) + np.float32(zero_point), 0.0, 255.0)
    return q.astype(np.uint8)


def dequantize_uint8(q, scale, zero_point: int = 128) -> np.ndarray:
    q = np.asarray(q, dtype=np.uint8).astype(np.float32)
    s = _broadcast_scale(scale, np.asarray(q).ndim, 1)
    return ((q - np.float32(zero_point)) * s).astype(np.float32)


def qdq_uint8(x, scale, zero_point: int = 128) -> np.ndarray:
    return dequantize_uint8(quantize_uint8(x, scale, zero_point), scale, zero_point)


def quantize_int8(x, scale, zero_point=0, axis: int | None = 1) -> np.ndarray:
    """Quantize float32 array to int8 with per-tensor or per-channel scale.

    ``scale`` may be a scalar, or a vector mapped along ``axis`` of ``x`` (default axis 1 for
    linear weights [out_features, in_features]).
    """
    x = np.asarray(x, dtype=np.float32)
    s = _broadcast_scale(scale, x.ndim, axis)
    if np.any(s <= 0):
        raise ValueError("scale must be strictly positive")
    zp = np.asarray(zero_point, dtype=np.float32)
    q = np.clip(np.rint(x / s) + zp, -128.0, 127.0)
    return q.astype(np.int8)


def dequantize_int8(q, scale, zero_point=0, axis: int | None = 1) -> np.ndarray:
    q = np.asarray(q)
    qf = q.astype(np.float32)
    s = _broadcast_scale(scale, qf.ndim, axis if qf.ndim > 1 else 0)
    return ((qf - np.asarray(zero_point, dtype=np.float32)) * s).astype(np.float32)


def symmetric_weight_scale(weights, axis: int = 1, qmax: int = 127,
                           eps: float = EPS) -> np.ndarray:
    """Symmetric per-channel weight scale ``max|W| / qmax`` along ``axis``."""
    w = np.asarray(weights, dtype=np.float32)
    amax = np.max(np.abs(w), axis=axis, keepdims=True)
    return np.maximum(amax / float(qmax), eps).astype(np.float32)


def _broadcast_axis_for_reduced_axis(axis: int) -> int:
    if axis == 1:
        return 0
    if axis == 0:
        return 1
    raise ValueError("axis must be 0 or 1 for per-channel weight quantization")


def quantize_weights_symmetric(weights, axis: int = 1, qmax: int = 127):
    """Return (int8_codes, scale) with symmetric per-channel weight quantization.

    ``axis`` is the reduction axis used to compute one scale per channel: for a matrix
    [out_features, in_features], axis=1 computes one scale per output row and returns a 1-D
    scale of length out_features.
    """
    w = np.asarray(weights, dtype=np.float32)
    if w.ndim != 2:
        raise ValueError("weights must be 2-D")
    scale = symmetric_weight_scale(w, axis=axis, qmax=qmax).reshape(-1)
    baxis = _broadcast_axis_for_reduced_axis(axis)
    codes = quantize_int8(w, scale, zero_point=0, axis=baxis)
    return codes, scale


def dequantize_weights_symmetric(codes, scale, axis: int = 1) -> np.ndarray:
    s = np.asarray(scale, dtype=np.float32).reshape(-1)
    return dequantize_int8(codes, s, zero_point=0, axis=_broadcast_axis_for_reduced_axis(axis))
