"""Conventional corpus WER/CER, aggregation and paired clip bootstrap.

Conventional normalisation follows the public release scorer: NFC, Greek question mark to '?',
punctuation removed, lowercase, whitespace collapsed; accents and final sigma are preserved.
WER/CER are corpus-level (total edits / total reference units). Macro averages per-group WERs
equally; pooled divides total edits by total reference words. They are different quantities and
are reported separately. Greek macro excludes English sets explicitly rather than by heuristic.
"""
from __future__ import annotations

import random
import re
import unicodedata
from collections import defaultdict

_PUNCT = {ord(c): None for c in ".,;:!?…·\"'‘’“”()[]{}«»„‟‹›-–—/\\|@#%&*+=<>~^_`"}
_PUNCT[0x037E] = None  # Greek question mark


def score_form(text: str) -> str:
    text = unicodedata.normalize("NFC", str(text)).translate({0x037E: ord("?")})
    text = text.translate(_PUNCT)
    return re.sub(r"\s+", " ", text).strip().lower()


def edit_counts(ref: list[str], hyp: list[str]) -> tuple[int, int, int]:
    """Levenshtein backtrace returning (substitutions, deletions, insertions)."""
    n, m = len(ref), len(hyp)
    dp = [[(0, 0, 0, 0)] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        dp[i][0] = (i, 0, i, 0)
    for j in range(1, m + 1):
        dp[0][j] = (j, 0, 0, j)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if ref[i - 1] == hyp[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
                continue
            sub = (dp[i - 1][j - 1][0] + 1, dp[i - 1][j - 1][1] + 1,
                   dp[i - 1][j - 1][2], dp[i - 1][j - 1][3])
            dele = (dp[i - 1][j][0] + 1, dp[i - 1][j][1], dp[i - 1][j][2] + 1,
                    dp[i - 1][j][3])
            ins = (dp[i][j - 1][0] + 1, dp[i][j - 1][1], dp[i][j - 1][2],
                   dp[i][j - 1][3] + 1)
            dp[i][j] = min(sub, dele, ins, key=lambda x: x[0])
    return dp[n][m][1], dp[n][m][2], dp[n][m][3]


def word_metrics(refs, hyps) -> dict:
    refs = list(refs)
    hyps = list(hyps)
    if len(refs) != len(hyps):
        raise ValueError(f"line count differs: {len(refs)} vs {len(hyps)}")
    s = d = i = rw = hw = 0
    per_utterance = []
    for r, h in zip(refs, hyps):
        rt = score_form(r).split()
        ht = score_form(h).split()
        a, b, c = edit_counts(rt, ht)
        per_utterance.append({"ref_words": len(rt), "edits": a + b + c,
                              "substitutions": a, "deletions": b, "insertions": c})
        s += a; d += b; i += c; rw += len(rt); hw += len(ht)
    return {
        "wer": (s + d + i) / rw if rw else None,
        "substitutions": s, "deletions": d, "insertions": i,
        "reference_words": rw, "hypothesis_words": hw, "utterances": len(refs),
        "per_utterance": per_utterance,
    }


def char_metrics(refs, hyps) -> dict:
    refs = list(refs)
    hyps = list(hyps)
    if len(refs) != len(hyps):
        raise ValueError(f"line count differs: {len(refs)} vs {len(hyps)}")
    s = d = i = rc = 0
    for r, h in zip(refs, hyps):
        rt = list(score_form(r).replace(" ", ""))
        ht = list(score_form(h).replace(" ", ""))
        a, b, c = edit_counts(rt, ht)
        s += a; d += b; i += c; rc += len(rt)
    return {"cer": (s + d + i) / rc if rc else None, "reference_chars": rc,
            "utterances": len(refs)}


def macro_mean(values) -> float | None:
    vals = [float(v) for v in values if v is not None]
    return sum(vals) / len(vals) if vals else None


def pooled_wer(per_group: dict[str, dict]) -> float | None:
    words = sum(int(g.get("reference_words", 0)) for g in per_group.values())
    edits = sum(int(g.get("substitutions", 0) + g.get("deletions", 0) + g.get("insertions", 0))
                for g in per_group.values())
    return edits / words if words else None


ENGLISH_GROUP_MARKERS = ("libri", "ls_clean", "ls_other", "ls-clean", "ls-other")


def aggregate_groups(refs, hyps, groups, *, greek_exclude_markers=ENGLISH_GROUP_MARKERS) -> dict:
    """Compute per-group metrics, macro, pooled and an explicit Greek-only macro."""
    by = defaultdict(lambda: ([], []))
    for r, h, g in zip(refs, hyps, groups):
        by[str(g)][0].append(r)
        by[str(g)][1].append(h)
    per_group = {g: word_metrics(rs, hs) for g, (rs, hs) in sorted(by.items())}
    greek_names = [g for g in per_group
                   if not any(m in g.lower() for m in greek_exclude_markers)]
    return {
        "per_group": per_group,
        "macro_wer": macro_mean(v["wer"] for v in per_group.values()),
        "greek_macro_wer": macro_mean(per_group[g]["wer"] for g in greek_names) if greek_names else None,
        "pooled_wer": pooled_wer(per_group),
        "greek_groups": greek_names,
    }


def paired_bootstrap_ci(ref_words, edits_a, edits_b, *, groups=None, n_boot: int = 2000,
                        seed: int = 0, alpha: float = 0.05) -> dict:
    """Paired cluster bootstrap of corpus WER difference A - B.

    If ``groups`` is provided, whole groups are resampled with replacement; otherwise clips are
    resampled. Positive difference means A is worse than B.
    """
    rw = [int(x) for x in ref_words]
    ea = [int(x) for x in edits_a]
    eb = [int(x) for x in edits_b]
    if not (len(rw) == len(ea) == len(eb)):
        raise ValueError("length mismatch")
    if groups is not None and len(groups) != len(rw):
        raise ValueError("groups length mismatch")
    if n_boot < 1 or not (0 < alpha < 1):
        raise ValueError("invalid n_boot/alpha")
    if groups is None:
        units = [[i] for i in range(len(rw))]
    else:
        gmap = defaultdict(list)
        for i, g in enumerate(groups):
            gmap[str(g)].append(i)
        units = list(gmap.values())

    def wer(indices, edits):
        n = sum(rw[i] for i in indices)
        return sum(edits[i] for i in indices) / n if n else 0.0

    all_idx = list(range(len(rw)))
    wa, wb = wer(all_idx, ea), wer(all_idx, eb)
    rng = random.Random(seed)
    diffs = []
    for _ in range(n_boot):
        sampled = [rng.choice(units) for _ in units]
        idx = [i for unit in sampled for i in unit]
        diffs.append(wer(idx, ea) - wer(idx, eb))
    diffs.sort()
    lo = diffs[int(alpha / 2 * n_boot)]
    hi = diffs[min(n_boot - 1, int((1 - alpha / 2) * n_boot))]
    return {
        "wer_a": wa, "wer_b": wb, "delta": wa - wb,
        "ci95_low": lo, "ci95_high": hi,
        "n_units": len(units), "n_boot": n_boot, "seed": seed,
        "unit": "group" if groups is not None else "clip",
        "alpha": alpha,
    }
