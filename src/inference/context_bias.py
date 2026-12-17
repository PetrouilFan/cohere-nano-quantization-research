"""Contextual vocabulary logit biasing.

The validated method in the project is flat token bias at strength 2.0 (C1 method): every token
of every listed term receives an additive bonus, optionally skipped when the model's maximum
softmax probability is already high (confidence gate). Trie/prefix variants and confidence
gating did not beat flat bias in the small Greek-focused evaluation; treat alternative modes as
experimental.
"""
from __future__ import annotations

import numpy as np


def apply_flat_bias(logits, token_ids, strength: float = 2.0, gate: float | None = None) -> np.ndarray:
    """Return logits copy with +strength added to each token id (optionally gated)."""
    out = np.asarray(logits, dtype=np.float32).copy()
    if strength <= 0:
        raise ValueError("strength must be positive")
    if gate is not None:
        p = np.exp(out - np.max(out))
        p = p / np.sum(p)
        if float(np.max(p)) >= float(gate):
            return out
    for tok in token_ids:
        if 0 <= int(tok) < out.shape[-1]:
            out[..., int(tok)] += float(strength)
        else:
            raise ValueError(f"token id {tok} outside vocabulary size {out.shape[-1]}")
    return out


def maybe_apply_bias(logits, token_ids, *, strength: float = 2.0,
                     gate: float | None = None) -> np.ndarray:
    if not token_ids:
        return np.asarray(logits, dtype=np.float32).copy()
    return apply_flat_bias(logits, token_ids, strength=strength, gate=gate)
