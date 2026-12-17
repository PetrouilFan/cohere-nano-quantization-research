"""Orthonormal Hadamard rotation utilities (float64/float32 reference implementations).

The rotated W8A8 research graph applies a deterministic blockwise 3 x 256 Hadamard transform to
768-channel residual activations before quantization, and restores with RMS unit normalization,
blockwise normalized FWHT and a learned/calibrated gamma_out vector. Rotation itself is an
orthogonal change of basis in exact arithmetic; float32 execution introduces ~1e-7 relative
rounding differences and downstream quantization thresholds amplify 1-ULP differences.
"""
from __future__ import annotations

import math
import numpy as np

RESTORE_EPS = 2.441406243836042e-10


def dense_hadamard(n: int = 256, normalize: bool = True) -> np.ndarray:
    if n < 1 or (n & (n - 1)) != 0:
        raise ValueError("Hadamard size must be a power of two")
    h = np.array([[1.0]], dtype=np.float64)
    while h.shape[0] < n:
        h = np.block([[h, h], [h, -h]])
    return h / math.sqrt(n) if normalize else h


def fwht(x: np.ndarray, *, normalize: bool = True) -> np.ndarray:
    """Fast Walsh-Hadamard transform along the last axis (power-of-two length)."""
    arr = np.asarray(x, dtype=np.float64)
    shape = arr.shape
    v = arr.copy()
    n = shape[-1]
    if n < 1 or (n & (n - 1)) != 0:
        raise ValueError("FWHT length must be a power of two")
    h = 1
    while h < n:
        v = v.reshape(shape[:-1] + (n // (2 * h), 2, h))
        a = v[..., 0, :].copy()
        b = v[..., 1, :].copy()
        v = np.stack([a + b, a - b], axis=-2).reshape(shape)
        h *= 2
    if normalize:
        v = v / math.sqrt(n)
    return v


def fwht_blocks(x: np.ndarray, block: int = 256) -> np.ndarray:
    """Blockwise normalized FWHT on the last axis (e.g. 768 = 3 x 256)."""
    arr = np.asarray(x, dtype=np.float64)
    n = arr.shape[-1]
    if n % block:
        raise ValueError(f"last dimension {n} is not divisible by block {block}")
    out = np.empty_like(arr)
    for g in range(n // block):
        sl = slice(g * block, (g + 1) * block)
        out[..., sl] = fwht(arr[..., sl], normalize=True)
    return out


def restore_hidden(q_uint8, out_scale: float, gamma_out, valid: int | None = None,
                   eps: float = RESTORE_EPS) -> np.ndarray:
    """Restore float32 hidden states from uint8 residual codes using fast FWHT.

    ``q_uint8`` is [1, T, C] or [T, C]; returns [1, T', C] float32 where T' = valid or T.
    """
    q = np.asarray(q_uint8)
    x = (q.astype(np.float64) - 128.0) * float(out_scale)
    if x.ndim == 3:
        x = x[0]
    if x.ndim != 2:
        raise ValueError(f"expected [T,C] or [1,T,C] codes, got {np.asarray(q_uint8).shape}")
    gamma = np.asarray(gamma_out, dtype=np.float64).reshape(-1)
    if gamma.size != x.shape[1]:
        raise ValueError(f"gamma_out has {gamma.size} values, expected {x.shape[1]}")
    xn = x / np.sqrt(np.mean(x ** 2, axis=-1, keepdims=True) + eps)
    y = fwht_blocks(xn) * gamma.reshape(1, -1)
    if valid is not None:
        y = y[: int(valid)]
    return y.astype(np.float32)[None, :, :]


def restore_hidden_dense(q_uint8, out_scale: float, gamma_out, valid: int | None = None,
                         eps: float = RESTORE_EPS) -> np.ndarray:
    """Dense matrix reference implementation of :func:`restore_hidden`."""
    q = np.asarray(q_uint8)
    x = (q.astype(np.float64) - 128.0) * float(out_scale)
    if x.ndim == 3:
        x = x[0]
    gamma = np.asarray(gamma_out, dtype=np.float64).reshape(-1)
    if gamma.size != x.shape[1]:
        raise ValueError(f"gamma_out has {gamma.size} values, expected {x.shape[1]}")
    xn = x / np.sqrt(np.mean(x ** 2, axis=-1, keepdims=True) + eps)
    width = xn.shape[1]
    block = 256 if width % 256 == 0 else width
    if block < 1 or (block & (block - 1)) != 0 or width % block:
        raise ValueError("hidden width must be a power of two or divisible by 256")
    h = dense_hadamard(block, normalize=True)
    y = np.empty_like(xn)
    for g in range(width // block):
        sl = slice(g * block, (g + 1) * block)
        y[:, sl] = (xn[:, sl] @ h.T) * gamma[sl].reshape(1, -1)
    if valid is not None:
        y = y[: int(valid)]
    return y.astype(np.float32)[None, :, :]


def rotate_linear_pair(x, weight, h) -> tuple[np.ndarray, np.ndarray]:
    """Return (x_rot, W_rot) such that x_rot @ W_rot == x @ W for y = x @ W.

    With orthonormal symmetric ``h`` (h @ h.T = I): x_rot = x @ h.T, W_rot = h @ W.
    Uses float64 to isolate the mathematical rotation equivalence from float32 kernel noise.
    """
    xf = np.asarray(x, dtype=np.float64)
    wf = np.asarray(weight, dtype=np.float64)
    hf = np.asarray(h, dtype=np.float64)
    if xf.shape[-1] != hf.shape[0] or wf.shape[0] != hf.shape[0]:
        raise ValueError("activation/weight input dimensions must match Hadamard size")
    return xf @ hf.T, hf @ wf


def rotation_equivalence_error(x, weight, h) -> dict:
    x = np.asarray(x, dtype=np.float64)
    w = np.asarray(weight, dtype=np.float64)
    y = x @ w
    xr, wr = rotate_linear_pair(x, w, h)
    yr = xr @ wr
    denom = max(float(np.linalg.norm(y)), 1e-12)
    return {
        "max_abs": float(np.max(np.abs(y - yr))),
        "rel_l2": float(np.linalg.norm(y - yr) / denom),
    }
