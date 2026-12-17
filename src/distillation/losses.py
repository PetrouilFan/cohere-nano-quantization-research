"""Numpy reference implementations of distillation/auxiliary losses.

Used to document the Phase 5.12 loss matrix (hidden MSE, cosine, temperature-scaled KL,
cross-entropy and their combination). The combined KD5 candidate was rejected after it failed
to replicate on independent confirmation; these functions are reusable numerical tools, not a
claim that distillation improves recognition. Numpy implementation keeps the research core
lightweight; gradients are not implemented.
"""
from __future__ import annotations

import numpy as np

EPS = 1e-12


def log_softmax(logits, axis: int = -1) -> np.ndarray:
    x = np.asarray(logits, dtype=np.float64)
    m = np.max(x, axis=axis, keepdims=True)
    shifted = x - m
    return shifted - np.log(np.sum(np.exp(shifted), axis=axis, keepdims=True) + EPS)


def kl_divergence_temperature(student_logits, teacher_logits, *, temperature: float = 1.0,
                              reduction: str = "mean") -> float:
    """KL(teacher || student) between temperature-softened distributions.

    Multiplied by T^2 for gradient-scale preservation (Hinton et al.). Works for logits of
    shape [..., vocab]; reduction 'mean' averages over leading dimensions.
    """
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    s = np.asarray(student_logits, dtype=np.float64) / float(temperature)
    t = np.asarray(teacher_logits, dtype=np.float64) / float(temperature)
    if s.shape != t.shape:
        raise ValueError(f"shape mismatch: {s.shape} vs {t.shape}")
    log_s = log_softmax(s, axis=-1)
    log_t = log_softmax(t, axis=-1)
    p_t = np.exp(log_t)
    per_position = np.sum(p_t * (log_t - log_s), axis=-1) * (float(temperature) ** 2)
    if reduction == "none":
        return per_position
    if reduction == "sum":
        return float(np.sum(per_position))
    return float(np.mean(per_position))


def hidden_mse(student_hidden, teacher_hidden, reduction: str = "mean") -> float:
    s = np.asarray(student_hidden, dtype=np.float64)
    t = np.asarray(teacher_hidden, dtype=np.float64)
    if s.shape != t.shape:
        raise ValueError(f"shape mismatch: {s.shape} vs {t.shape}")
    mse = np.mean((s - t) ** 2, axis=-1)
    if reduction == "none":
        return mse
    return float(np.mean(mse))


def cosine_loss(student_hidden, teacher_hidden) -> float:
    """1 - cosine similarity averaged over leading dimensions (last axis = hidden)."""
    s = np.asarray(student_hidden, dtype=np.float64)
    t = np.asarray(teacher_hidden, dtype=np.float64)
    if s.shape != t.shape:
        raise ValueError(f"shape mismatch: {s.shape} vs {t.shape}")
    dot = np.sum(s * t, axis=-1)
    denom = np.linalg.norm(s, axis=-1) * np.linalg.norm(t, axis=-1)
    cos = dot / np.maximum(denom, EPS)
    return float(np.mean(1.0 - cos))


def cross_entropy_from_logits(logits, targets) -> float:
    logp = log_softmax(logits, axis=-1)
    tgt = np.asarray(targets, dtype=np.int64)
    if tgt.shape != logp.shape[:-1]:
        raise ValueError(f"target shape {tgt.shape} incompatible with logits {logp.shape}")
    return float(-np.mean(logp[np.arange(tgt.size).reshape(tgt.shape), tgt]))


def combined_distillation_loss(student_logits, teacher_logits, *, student_hidden=None,
                               teacher_hidden=None, targets=None,
                               lam_kd: float = 1.0, lam_ce: float = 0.25,
                               lam_hidden: float = 0.2, lam_cos: float = 0.05,
                               temperature: float = 1.0) -> dict:
    """Weighted combination used in the research loss matrix (returns components + total)."""
    out = {}
    total = 0.0
    if lam_kd:
        out["kd_kl"] = kl_divergence_temperature(student_logits, teacher_logits,
                                                 temperature=temperature)
        total += lam_kd * out["kd_kl"]
    if lam_ce:
        if targets is None:
            raise ValueError("targets required when lam_ce > 0")
        out["ce"] = cross_entropy_from_logits(student_logits, targets)
        total += lam_ce * out["ce"]
    if lam_hidden or lam_cos:
        if student_hidden is None or teacher_hidden is None:
            raise ValueError("student_hidden/teacher_hidden required for hidden losses")
        if lam_hidden:
            out["hidden_mse"] = hidden_mse(student_hidden, teacher_hidden)
            total += lam_hidden * out["hidden_mse"]
        if lam_cos:
            out["cosine_loss"] = cosine_loss(student_hidden, teacher_hidden)
            total += lam_cos * out["cosine_loss"]
    out["total"] = float(total)
    out["weights"] = {"kd": lam_kd, "ce": lam_ce, "hidden_mse": lam_hidden, "cos": lam_cos}
    return out
