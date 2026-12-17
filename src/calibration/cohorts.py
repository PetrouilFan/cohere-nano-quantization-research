"""Deterministic, leakage-aware cohort selection from local metadata records.

Records are plain Python dicts (e.g. JSONL rows with id/set/language fields). No audio paths
are required by these functions; callers handle local data access under dataset licences.
"""
from __future__ import annotations

import random
from collections import Counter, defaultdict


def find_overlap(ids_a, ids_b) -> set:
    return set(map(str, ids_a)) & set(map(str, ids_b))


def check_disjoint(groups: dict[str, list]) -> dict:
    """Check pairwise disjointness of ID lists keyed by cohort name."""
    names = sorted(groups)
    overlaps = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ov = find_overlap(groups[a], groups[b])
            if ov:
                overlaps[f"{a} vs {b}"] = sorted(ov)
    return {"disjoint": not overlaps, "overlaps": overlaps}


def select_stratified(rows: list[dict], n_per_group: int, *, group_key: str = "set",
                      id_key: str = "id", seed: int = 0,
                      exclude_ids=()) -> list[dict]:
    """Deterministically select up to ``n_per_group`` rows per group, excluding locked IDs.

    Sorting by string ID before seeded shuffling makes selection independent of input order.
    Raises if any group has fewer eligible rows than requested.
    """
    excluded = set(map(str, exclude_ids))
    by_group: dict[str, dict[str, dict]] = defaultdict(dict)
    for row in rows:
        rid = str(row[id_key])
        if rid in excluded:
            continue
        g = str(row.get(group_key, "unknown"))
        if rid in by_group[g]:
            raise ValueError(f"duplicate id {rid!r} in group {g!r}")
        by_group[g][rid] = row
    rng = random.Random(seed)
    selected = []
    for g in sorted(by_group):
        ids = sorted(by_group[g])
        rng.shuffle(ids)
        if len(ids) < n_per_group:
            raise ValueError(f"group {g!r} has {len(ids)} eligible rows; need {n_per_group}")
        for rid in sorted(ids[:n_per_group]):
            selected.append(by_group[g][rid])
    return selected


def manifest_summary(rows: list[dict], *, group_key: str = "set",
                     id_key: str = "id", duration_key: str | None = "duration") -> dict:
    counts = Counter(str(r.get(group_key, "unknown")) for r in rows)
    ids = [str(r[id_key]) for r in rows]
    summary = {
        "n": len(rows),
        "groups": dict(sorted(counts.items())),
        "unique_ids": len(set(ids)),
        "duplicate_ids": len(ids) - len(set(ids)),
    }
    if duration_key and all(duration_key in r for r in rows):
        summary["duration_s"] = float(sum(float(r[duration_key]) for r in rows))
    return summary
