"""Symmetric group-wise INT4 weight quantization simulation (MatMulNBits-style).

This is a small numpy reference for analysing weight-only INT4 quantization. It is not the
ONNX Runtime kernel and does not claim bit-identical to ORT MatMulNBits; activations remain
floating point here as in the distributed INT4 representation.
"""
from __future__ import annotations

import numpy as np

from .qdq import dequantize_int8


def quantize_int4_blocks(weights, block_size: int = 32, qmax: int = 7):
    """Quantize the last axis of ``weights`` in symmetric signed 4-bit blocks.

    Returns (codes int8 in [-qmax, qmax], scales float32 matching weights.shape[:-1] + (n_blocks,)).
    """
    w = np.asarray(weights, dtype=np.float32)
    if block_size < 2:
        raise ValueError("block_size must be at least 2")
    n = w.shape[-1]
    n_blocks = (n + block_size - 1) // block_size
    pad = n_blocks * block_size - n
    if pad:
        w = np.concatenate([w, np.zeros(w.shape[:-1] + (pad,), dtype=np.float32)], axis=-1)
    blocks = w.reshape(w.shape[:-1] + (n_blocks, block_size))
    amax = np.max(np.abs(blocks), axis=-1, keepdims=True)
    scales = np.maximum(amax / float(qmax), 1e-12).astype(np.float32)
    codes = np.clip(np.rint(blocks / scales), -qmax, qmax).astype(np.int8)
    return codes.reshape(w.shape), scales.squeeze(-1)


def dequantize_int4_blocks(codes, scales, block_size: int = 32, original_last_dim: int | None = None) -> np.ndarray:
    codes = np.asarray(codes, dtype=np.int8)
    scales = np.asarray(scales, dtype=np.float32)
    n = codes.shape[-1]
    n_blocks = scales.shape[-1]
    if n_blocks * block_size < n:
        raise ValueError("scales do not cover code length")
    w = codes.astype(np.float32).reshape(codes.shape[:-1] + (n_blocks, block_size))
    w = w * scales[..., None]
    w = w.reshape(codes.shape)
    if original_last_dim is not None:
        w = w[..., :original_last_dim]
    return w.astype(np.float32)


def pack_int4_codes(codes) -> np.ndarray:
    """Pack signed int4 codes ([-8, 7] stored in int8) two per uint8 byte along last axis."""
    c = np.asarray(codes, dtype=np.int8)
    if c.min() < -8 or c.max() > 7:
        raise ValueError("codes outside signed int4 range")
    n = c.shape[-1]
    if n % 2:
        c = np.concatenate([c, np.zeros(c.shape[:-1] + (1,), dtype=np.int8)], axis=-1)
    u = (c.astype(np.int16) & 0x0F).astype(np.uint8)
    u = u.reshape(u.shape[:-1] + (-1, 2))
    packed = (u[..., 0] | (u[..., 1] << 4)).astype(np.uint8)
    return packed


def unpack_int4_codes(packed, n: int | None = None) -> np.ndarray:
    p = np.asarray(packed, dtype=np.uint8)
    lo = (p & 0x0F).astype(np.int8)
    hi = ((p >> 4) & 0x0F).astype(np.int8)
    lo = np.where(lo >= 8, lo - 16, lo).astype(np.int8)
    hi = np.where(hi >= 8, hi - 16, hi).astype(np.int8)
    out = np.stack([lo, hi], axis=-1).reshape(p.shape[:-1] + (-1,))
    return out if n is None else out[..., :n]
