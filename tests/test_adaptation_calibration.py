from __future__ import annotations

import numpy as np
import pytest

from adaptation import (
    code_change_stats, count_lora_params, lora_effective_weight,
    merge_rank_correction_into_codes,
)
from calibration import (
    absmax_scale, calibrate_activation_scale, check_disjoint, find_overlap,
    manifest_summary, per_channel_weight_scale, percentile_clip_scale,
    scale_error_report, select_stratified,
)


def test_lora_merge_shape_and_formula():
    w = np.zeros((6, 4), dtype=np.float32)
    a = np.ones((2, 4), dtype=np.float32)
    b = np.full((6, 2), 0.25, dtype=np.float32)
    out = lora_effective_weight(w, a, b, alpha=4.0, rank=2)
    assert out.shape == w.shape
    assert np.allclose(out, 1.0)  # (4/2) * 0.25 * 2(inner k) = 1.0
    assert count_lora_params(4, 6, 2) == 20


def test_lora_merge_shape_validation():
    with pytest.raises(ValueError):
        lora_effective_weight(np.zeros((4, 4)), np.zeros((2, 3)), np.zeros((4, 2)))


def test_merge_rank_correction_into_codes_is_lossy_and_bounded():
    codes = np.zeros((4, 5), dtype=np.int8)
    scale = np.array([0.01, 0.02, 0.01, 0.02], dtype=np.float32)
    a = np.ones((2, 5), dtype=np.float32)
    b = np.array([[1.0, 0.0], [0.0, 0.0], [2.0, 1.0], [-1.0, 0.5]], dtype=np.float32)
    merged, stats = merge_rank_correction_into_codes(codes, scale, a, b)
    assert merged.dtype == np.int8 and merged.shape == codes.shape
    assert stats["rank"] == 2 and stats["param_count"] == a.size + b.size
    assert stats["changed"] > 0 and stats["changed"] <= codes.size
    assert merged.min() >= -128 and merged.max() <= 127
    # row 1 has delta 0 -> unchanged; row 0 delta = 1*ones in weight units / 0.01 = 100 LSB
    assert np.all(merged[0] == 100) and np.all(merged[1] == 0)
    assert code_change_stats(codes, merged)["changed_fraction"] == pytest.approx(stats["changed_fraction"])


def test_calibration_outlier_clipping_reduces_range():
    rng = np.random.default_rng(0)
    x = rng.standard_normal((10000,)).astype(np.float32) * 0.5
    x[:20] = 500.0  # 0.2% extreme outliers
    q99 = percentile_clip_scale(x, qmax=127, percentile=99.5)
    assert q99[0] < absmax_scale(x, qmax=127)
    info = calibrate_activation_scale([x], qmax=127, percentile=99.5)
    assert info["clipped_fraction"] > 0 and info["range_reduction_factor"] > 1
    report = scale_error_report(x, info["scale"])
    assert report["clipped_fraction"] > 0 and report["rel_l2"] > 0


def test_calibration_determinism_and_validation():
    x = np.linspace(-1, 1, 101).astype(np.float32)
    a = calibrate_activation_scale([x], percentile=99.0)
    b = calibrate_activation_scale([x], percentile=99.0)
    assert a == b
    with pytest.raises(ValueError):
        percentile_clip_scale(x, percentile=101)


def test_per_channel_weight_scale_and_report():
    w = np.array([[1.0, -2.0], [0.1, 0.05]], dtype=np.float32)
    s = per_channel_weight_scale(w, axis=1)
    assert np.allclose(s, np.array([2 / 127, 0.1 / 127]))
    rep = scale_error_report(w[0], float(s[0]))
    assert rep["max_abs_error"] <= s[0] * 0.51


def test_cohort_selection_locked_exclusion_and_determinism():
    rows = [{"id": f"{g}-{i}", "set": g, "duration": 1.0}
            for g in ("el", "en") for i in range(10)]
    selected = select_stratified(rows, 3, group_key="set", id_key="id", seed=7,
                                 exclude_ids={"el-0", "en-0"})
    assert len(selected) == 6
    assert all(r["id"] not in {"el-0", "en-0"} for r in selected)
    selected_rev = select_stratified(list(reversed(rows)), 3, group_key="set", id_key="id", seed=7,
                                     exclude_ids={"el-0", "en-0"})
    assert selected == selected_rev
    assert manifest_summary(selected)["n"] == 6
    with pytest.raises(ValueError):
        select_stratified(rows, 11, group_key="set", id_key="id", seed=0)
    assert find_overlap(["a", "b"], ["b", "c"]) == {"b"}
    assert check_disjoint({"a": ["1"], "b": ["2"]})["disjoint"] is True
    assert check_disjoint({"a": ["1"], "b": ["1"]})["disjoint"] is False
