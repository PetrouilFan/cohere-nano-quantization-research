from __future__ import annotations

import numpy as np
import pytest

from distillation import (
    combined_distillation_loss, cosine_loss, cross_entropy_from_logits,
    hidden_mse, kl_divergence_temperature, log_softmax,
)
from evaluation import (
    aggregate_groups, char_metrics, edit_counts, macro_mean, paired_bootstrap_ci,
    pooled_wer, score_form, word_metrics,
)
from inference import (
    FrozenDecoderContract, apply_flat_bias, build_encoder_feed, feature_masks,
    maybe_apply_bias, validate_decoder_interfaces,
)


def test_distillation_losses():
    logits = np.array([[2.0, 0.0, -1.0], [0.5, 0.5, 0.5]])
    assert np.allclose(np.exp(log_softmax(logits)).sum(axis=-1), 1.0)
    assert kl_divergence_temperature(logits, logits) == pytest.approx(0.0, abs=1e-12)
    assert kl_divergence_temperature(logits * 2.0, logits, temperature=2.0) > 0
    h1 = np.array([[1.0, 0.0], [0.0, 1.0]])
    assert hidden_mse(h1, h1) == 0.0 and cosine_loss(h1, h1) == pytest.approx(0.0)
    assert hidden_mse(h1, h1 + 1) == pytest.approx(1.0)
    assert cosine_loss(h1, -h1) == pytest.approx(2.0)
    tgt = np.array([0, 1])
    ce = cross_entropy_from_logits(logits, tgt)
    assert ce > 0
    out = combined_distillation_loss(logits, logits * 1.1, student_hidden=h1,
                                     teacher_hidden=h1 + 0.1, targets=tgt)
    assert out["kd_kl"] >= 0 and out["ce"] == pytest.approx(ce)
    assert out["total"] == pytest.approx(1.0 * out["kd_kl"] + 0.25 * out["ce"]
                                         + 0.2 * out["hidden_mse"] + 0.05 * out["cosine_loss"])
    with pytest.raises(ValueError):
        hidden_mse(np.zeros((2, 3)), np.zeros((2, 4)))


def test_bias_and_encoder_feeds_and_decoder_contract():
    logits = np.zeros(8, dtype=np.float32)
    out = apply_flat_bias(logits, [1, 3], strength=2.0)
    assert out[1] == 2.0 and out[3] == 2.0 and out[0] == 0.0
    assert logits[1] == 0.0  # input not modified
    peaked = np.array([20.0, -20.0, -20.0, -20.0], dtype=np.float32)
    assert np.array_equal(apply_flat_bias(peaked, [1], 2.0, gate=0.9), peaked)
    assert apply_flat_bias(np.zeros(4, dtype=np.float32), [1], 2.0, gate=0.9)[1] == 2.0
    assert np.array_equal(maybe_apply_bias(logits, [], strength=2.0), logits)

    rng = np.random.default_rng(0)
    feats = rng.standard_normal((123, 128)).astype(np.float32)
    feed_r, valid = build_encoder_feed(feats, graph_mode="rotated")
    assert valid == (123 - 1) // 8 + 1 == 16
    assert feed_r["input_features"].shape == (1, 3500, 128)
    assert feed_r["attn_mask_q"].shape == (1, 1, 438, 438)
    assert feed_r["attn_mask_q"][0, 0, 0, valid - 1] == 128
    assert feed_r["attn_mask_q"][0, 0, 0, valid] == 0
    assert feed_r["conv_mask_q"][0, 0, valid - 1] == 255 and feed_r["conv_mask_q"][0, 0, valid] == 128
    feed_c, valid_c = build_encoder_feed(feats, graph_mode="calibrated")
    assert valid_c == valid and feed_c["attn_valid_mask"].dtype == bool
    assert feed_c["attn_valid_mask"][0, :valid].all() and not feed_c["attn_valid_mask"][0, valid:].any()
    assert feed_c["ffn_invalid_mask"][0, 0, :valid].sum() == 0
    with pytest.raises(ValueError):
        build_encoder_feed(np.zeros((3501, 128)), graph_mode="rotated")
    with pytest.raises(ValueError):
        feature_masks(0)

    meta = {"inputs": ["token_id", "position", "cross_mask", "self_k_0", "self_v_0",
                       "cross_k_0", "cross_v_0"],
            "outputs": ["logits", "out_self_k_0", "out_self_v_0"]}
    cache_meta = {"inputs": ["encoder_hidden"], "outputs": ["cross_k_0", "cross_v_0"]}
    summary = validate_decoder_interfaces(cache_meta, meta, meta)
    assert summary["n_self_cache_layers"] == 1 and summary["has_rotated_main"] is True
    with pytest.raises(ValueError):
        validate_decoder_interfaces(cache_meta, {"inputs": ["token_id"], "outputs": ["logits"]})
    contract = FrozenDecoderContract()
    assert contract.as_dict()["switch_position"] == 4


def test_conventional_normalisation_and_metrics():
    assert score_form("  Γειά, ΣΟΥ!  ") == "γειά σου"
    assert score_form("Τι κάνεις;") == "τι κάνεις"
    assert score_form("Τι κάνεις\u037e") == "τι κάνεις"
    # accents and final sigma are preserved
    assert score_form("άλλος") != score_form("αλλος")
    assert edit_counts(["a", "b"], ["a", "c"]) == (1, 0, 0)
    assert edit_counts(["a", "b"], ["a"]) == (0, 1, 0)
    assert edit_counts(["a"], ["a", "b"]) == (0, 0, 1)
    w = word_metrics(["Γεια σου", "Καλημέρα"], ["Γεια σου", "Καλημέρα!"])
    assert w["wer"] == 0.0 and w["utterances"] == 2
    assert w["reference_words"] == 3
    c = char_metrics(["abc"], ["axc"])
    assert 0 < c["cer"] < 1


def test_aggregation_macro_pooled_and_greek_only():
    refs = ["a b c d", "a b", "x y", "one two"]
    hyps = ["a b c x", "a b", "x z", "one"]
    groups = ["voxforge_test", "commonvoice_test", "ls_clean", "fleurs_test"]
    agg = aggregate_groups(refs, hyps, groups)
    # 3 edits / 10 reference words
    assert agg["pooled_wer"] == pytest.approx(3 / 10)
    # per-group WER: 0.25, 0, 0.5, 0.5 -> macro = 0.3125
    assert agg["macro_wer"] == pytest.approx((0.25 + 0.0 + 0.5 + 0.5) / 4)
    # Greek-only groups: voxforge, commonvoice, fleurs -> (0.25+0+0.5)/3
    assert agg["greek_macro_wer"] == pytest.approx((0.25 + 0.0 + 0.5) / 3)
    assert "ls_clean" not in agg["greek_groups"]
    assert macro_mean([0.1, 0.3]) == pytest.approx(0.2)
    assert pooled_wer(agg["per_group"]) == pytest.approx(agg["pooled_wer"])


def test_paired_bootstrap():
    rw = [10] * 6
    e = [1] * 6
    same = paired_bootstrap_ci(rw, e, e, n_boot=200, seed=0)
    assert same["delta"] == 0.0 and same["ci95_low"] == 0.0 and same["ci95_high"] == 0.0
    ea = [3] * 6
    worse = paired_bootstrap_ci(rw, ea, e, n_boot=200, seed=0)
    assert worse["delta"] == pytest.approx(0.2)
    assert worse["ci95_low"] <= worse["delta"] <= worse["ci95_high"]
    groups = ["el", "el", "el", "en", "en", "en"]
    g = paired_bootstrap_ci(rw, ea, e, groups=groups, n_boot=200, seed=1)
    assert g["unit"] == "clip_within_group" and g["n_units"] == 6 and g["n_groups"] == 2
    with pytest.raises(ValueError):
        paired_bootstrap_ci(rw, ea, e[:-1])


def test_paired_bootstrap_stratified_clip_semantics_and_sign_flip():
    from evaluation.metrics import paired_bootstrap_ci, paired_sign_flip_pvalue
    rw = [10, 10, 10, 10, 10, 10]
    ea = [6, 6, 1, 1, 5, 5]
    eb = [5, 5, 2, 2, 4, 4]
    groups = ["g1", "g1", "g1", "g2", "g2", "g2"]
    res = paired_bootstrap_ci(rw, ea, eb, groups=groups, n_boot=50, seed=1)
    # stratified clips: unit count equals number of recordings, not groups
    assert res["unit"] == "clip_within_group"
    assert res["n_units"] == 6 and res["n_groups"] == 2
    assert paired_bootstrap_ci(rw, ea, ea, n_boot=20, seed=0)["delta"] == 0.0
    same = paired_sign_flip_pvalue(rw, ea, ea, n_swaps=100, seed=0)
    assert same["p_two_sided"] == 1.0
    diff = paired_sign_flip_pvalue(rw, [10, 10, 10, 10, 10, 10], [0, 0, 0, 0, 0, 0], n_swaps=99, seed=0)
    assert diff["p_two_sided"] <= 0.05
