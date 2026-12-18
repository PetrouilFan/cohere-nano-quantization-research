#!/usr/bin/env python3
"""Exploratory reference-transcript-free failure-aware configuration selection.

The selector is deliberately simple and deterministic:

1. Count observable generation-limit terminations for each candidate on the
   sampled calibration recordings.
2. Restrict to candidates with the minimum observed count.
3. Among tied candidates select the lowest hidden relative-L2 metric mean.
4. Break metric ties within 1e-12 * max(1, |minimum|) by lexicographically
   earlier candidate_id, matching the frozen Phase 5.24 protocol.

Generation-limit terminations are represented by the stored ``hit_limit``
metadata (which equals ``not eos`` in the audited records); missing-EOS and
generation-limit flags are not added together, avoiding double counting.
This module does not read transcripts, WER, reference word counts, evaluation
failure outcomes or recording-specific labels outside the supplied calibration
subset arrays.
"""
from __future__ import annotations
from typing import Sequence
import numpy as np


def argmin_lexicographic(values: Sequence[float], candidate_ids: Sequence[str],
                         tie_tol: float = 1e-12) -> int:
    """Return index of minimum value, breaking near-ties lexicographically."""
    arr = np.asarray(values, dtype=np.float64)
    if arr.ndim != 1 or arr.size == 0 or arr.size != len(candidate_ids):
        raise ValueError("values and candidate_ids must be non-empty 1-D sequences of equal length")
    if not np.all(np.isfinite(arr)):
        raise ValueError("selection metric values must be finite")
    vmin = float(np.min(arr))
    tol = tie_tol * max(1.0, abs(vmin))
    near = [i for i, v in enumerate(arr) if abs(float(v) - vmin) <= tol]
    return int(min(near, key=lambda i: candidate_ids[i]))


def select_failure_aware(hit_counts: Sequence[int], metric_values: Sequence[float],
                         candidate_ids: Sequence[str], tie_tol: float = 1e-12) -> int:
    """Failure-aware hidden relative-L2 selection for one calibration subset.

    Parameters
    ----------
    hit_counts:
        Non-negative integer generation-limit counts per candidate on the
        sampled calibration recordings only.
    metric_values:
        Existing numerical fidelity metric per candidate (hidden rel-L2 mean
        over the same calibration subset).
    candidate_ids:
        Candidate identifiers in the same order; used for deterministic
        lexicographic tie-breaking.
    """
    counts = np.asarray(hit_counts)
    metrics = np.asarray(metric_values, dtype=np.float64)
    if counts.ndim != 1 or counts.size == 0 or counts.size != len(candidate_ids) or metrics.size != len(candidate_ids):
        raise ValueError("hit_counts, metric_values and candidate_ids must be equal-length 1-D sequences")
    if not np.all(np.isfinite(metrics)):
        raise ValueError("metric values must be finite")
    if np.any(counts < 0) or np.any(counts != np.floor(counts)):
        raise ValueError("hit_counts must be non-negative integers")
    # NaN/infinite counts are rejected explicitly.
    counts_f = counts.astype(np.float64)
    if not np.all(np.isfinite(counts_f)):
        raise ValueError("hit_counts must be finite")
    min_count = int(np.min(counts))
    eligible = [i for i, c in enumerate(counts.tolist()) if int(c) == min_count]
    sub_metrics = metrics[eligible]
    # Apply the frozen metric tie tolerance within the failure-count subset.
    vmin = float(np.min(sub_metrics))
    tol = tie_tol * max(1.0, abs(vmin))
    tied = [eligible[j] for j, v in enumerate(sub_metrics.tolist())
            if abs(float(v) - vmin) <= tol]
    return int(min(tied, key=lambda i: candidate_ids[i]))
