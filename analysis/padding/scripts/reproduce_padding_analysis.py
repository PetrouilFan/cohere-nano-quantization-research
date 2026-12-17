#!/usr/bin/env python3
"""Offline reproduction of the public padding-aware aggregates.

Reads only:
  * analysis/data/per_recording_derived_metrics_sanitized.csv (published in release v1.0.2;
    no speaker-cluster labels), and
  * sanitized aggregate results in analysis/padding/results/, and
  * the synthetic cluster-level fixture in analysis/padding/synthetic/.

No private artifacts, model, audio, tensor, network or speaker-cluster table is required.
Calculations that require the withheld speaker-cluster table (speaker-equal weighting,
cluster-bootstrap intervals for the real cohort, leave-one-cluster-out ranges) are verified
against the stored aggregate outputs, and the cluster-resampling procedure itself is exercised
on the public synthetic fixture. Example:
    python analysis/padding/scripts/reproduce_padding_analysis.py --check
"""
import argparse, csv, json, math
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[3]
PKG = REPO / "analysis" / "padding"
DATA = REPO / "analysis" / "data" / "per_recording_derived_metrics_sanitized.csv"
RES = PKG / "results"
SYN = PKG / "synthetic"
MAX_FRAMES = 438


def load_rows(path=DATA):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def _mae_col(system, region):
    return f"{system}_mae" if region == "full" else f"{system}_{region}_mae"


def calc(rows):
    n = len(rows)
    assert n == 96
    systems = ["frozen", "g2", "g4"]
    region_means = {}
    for s in systems:
        region_means[s] = {}
        for r in ["full", "valid", "padded"]:
            col = _mae_col(s, r)
            vals = [float(x[col]) for x in rows]
            region_means[s][r] = {
                "recording_mean": sum(vals) / n,
                "improved_count": (sum(float(x[col]) < float(x[_mae_col("frozen", r)]) for x in rows) if s != "frozen" else None),
                "worsened_count": (sum(float(x[col]) > float(x[_mae_col("frozen", r)]) for x in rows) if s != "frozen" else None),
            }
    # Region identity per recording (public CSV is rounded to 8 decimals)
    max_resid = 0.0
    for x in rows:
        v = int(x["valid_frames"]); p = MAX_FRAMES - v
        assert v > 0 and p > 0
        assert abs(float(x["padding_fraction"]) - p / MAX_FRAMES) < 2e-6
        for s in systems:
            full = float(x[_mae_col(s, "full")])
            recon = (v / MAX_FRAMES) * float(x[_mae_col(s, "valid")]) + (p / MAX_FRAMES) * float(x[_mae_col(s, "padded")])
            max_resid = max(max_resid, abs(full - recon))

    def decomp(a, b):
        cv = sum((int(x["valid_frames"]) / MAX_FRAMES) * (float(x[_mae_col(a, "valid")]) - float(x[_mae_col(b, "valid")])) for x in rows) / n
        cp = sum(((MAX_FRAMES - int(x["valid_frames"])) / MAX_FRAMES) * (float(x[_mae_col(a, "padded")]) - float(x[_mae_col(b, "padded")])) for x in rows) / n
        total = sum(float(x[_mae_col(a, "full")]) - float(x[_mae_col(b, "full")]) for x in rows) / n
        return {"total_mae_reduction": total, "valid_contribution": cv, "padded_contribution": cp,
                "residual": total - cv - cp, "valid_share_pct": 100 * cv / total if total else None,
                "padded_share_pct": 100 * cp / total if total else None}

    def wshare(weights):
        w = np.asarray(weights, float); w = w / w.sum()
        cv = np.array([(int(x["valid_frames"]) / MAX_FRAMES) * (float(x["frozen_valid_mae"]) - float(x["g4_valid_mae"])) for x in rows])
        cp = np.array([((MAX_FRAMES - int(x["valid_frames"])) / MAX_FRAMES) * (float(x["frozen_padded_mae"]) - float(x["g4_padded_mae"])) for x in rows])
        total = float((w * (cv + cp)).sum())
        return {"total_reduction": total, "padded_share_pct": 100 * float((w * cp).sum()) / total if total else None}

    nlang = {}
    for x in rows: nlang[x["language"]] = nlang.get(x["language"], 0) + 1
    weighting = {
        "recording_equal": wshare(np.ones(n)),
        "language_equal": wshare([1.0 / nlang[x["language"]] for x in rows]),
        "duration_feature_frames": wshare([float(x["feature_frames"]) for x in rows]),
        "valid_frame_weighted": wshare([float(x["valid_frames"]) for x in rows]),
    }
    # Leave-one-recording-out and leave-one-dataset-out shares are computable from public data.
    cv_arr = np.array([(int(x["valid_frames"]) / MAX_FRAMES) * (float(x["frozen_valid_mae"]) - float(x["g4_valid_mae"])) for x in rows])
    cp_arr = np.array([((MAX_FRAMES - int(x["valid_frames"])) / MAX_FRAMES) * (float(x["frozen_padded_mae"]) - float(x["g4_padded_mae"])) for x in rows])
    loro = []
    for i in range(n):
        keep = np.ones(n, bool); keep[i] = False
        loro.append(100 * cp_arr[keep].sum() / (cp_arr[keep].sum() + cv_arr[keep].sum()))
    lodo = []
    for ds in sorted({x["set"] for x in rows}):
        keep = np.array([x["set"] != ds for x in rows])
        lodo.append(100 * cp_arr[keep].sum() / (cp_arr[keep].sum() + cv_arr[keep].sum()))

    pads = [float(x["padding_fraction"]) for x in rows]
    valid = [int(x["valid_frames"]) for x in rows]

    def agg(system):
        rw = sum(int(x[f"{system}_ref_words"]) for x in rows)
        ew = sum(int(x[f"{system}_word_edits"]) for x in rows)
        cer_vals = [float(x[f"{system}_cer_pct"]) for x in rows]  # per-record CER; pooled CER not reconstructible without reference-char counts
        wers = []
        for ds in ["CommonVoice17/el", "FLEURS/el_gr", "STOMA"]:
            sub = [x for x in rows if x["set"] == ds]
            wers.append(100 * sum(int(x[f"{system}_word_edits"]) for x in sub) / sum(int(x[f"{system}_ref_words"]) for x in sub))
        return {"word_edits": ew, "ref_words": rw, "wer_pct": 100 * ew / rw,
                "greek3_macro_wer_pct": sum(wers) / 3}

    rec = {s: agg(s) for s in ["desktop", "frozen", "g2", "g4"]}
    paired = {}
    for a, b in [("frozen", "g2"), ("frozen", "g4"), ("g2", "g4")]:
        imp = tie = reg = 0
        diffs = []
        for x in rows:
            d = int(x[f"{b}_word_edits"]) - int(x[f"{a}_word_edits"])
            diffs.append(d)
            if d < 0: imp += 1
            elif d > 0: reg += 1
            else: tie += 1
        paired[f"{b}_vs_{a}"] = {
            "delta_wer_pp": rec[b]["wer_pct"] - rec[a]["wer_pct"],
            "delta_greek3_macro_pp": rec[b]["greek3_macro_wer_pct"] - rec[a]["greek3_macro_wer_pct"],
            "wer_improved_tied_regressed": [imp, tie, reg],
            "net_word_edits": sum(diffs),
            "total_abs_word_edit_change": sum(abs(d) for d in diffs),
        }
    def _bool(v):
        return str(v).strip().lower() in ("true", "1", "yes")
    changed = sum(_bool(x["transcript_changed_g4"]) for x in rows)
    changed_tied = sum(1 for x in rows if _bool(x["transcript_changed_g4"]) and int(x["g4_word_edits"]) == int(x["frozen_word_edits"]))
    rec_equal = sum(100 * (int(x["g4_word_edits"]) - int(x["frozen_word_edits"])) / int(x["frozen_ref_words"]) for x in rows) / n

    # Canonical paired bootstrap for WER (seed 5124, 2,000 replicates).
    rw = np.array([int(x["frozen_ref_words"]) for x in rows], float)
    ef = np.array([int(x["frozen_word_edits"]) for x in rows], float)
    eg = np.array([int(x["g4_word_edits"]) for x in rows], float)
    rng = np.random.default_rng(5124)
    idx = rng.integers(0, n, size=(2000, n))
    boot = 100 * (eg[idx].sum(1) - ef[idx].sum(1)) / rw[idx].sum(1)
    wer_ci = [float(np.quantile(boot, .025)), float(np.quantile(boot, .975))]
    # Greek macro WER canonical bootstrap (seed 5125).
    rngm = np.random.default_rng(5125); dm = np.zeros(2000)
    for ds in ["CommonVoice17/el", "FLEURS/el_gr", "STOMA"]:
        ii = np.array([i for i, x in enumerate(rows) if x["set"] == ds])
        pick = rngm.integers(0, len(ii), size=(2000, len(ii))); gp = ii[pick]
        dm += (100 * eg[gp].sum(1) / rw[gp].sum(1) - 100 * ef[gp].sum(1) / rw[gp].sum(1)) / 3
    gmacro_ci = [float(np.quantile(dm, .025)), float(np.quantile(dm, .975))]
    # Exact sign-flip enumeration for canonical WER over nonzero edit-change recordings.
    d_edits = np.array([int(x["g4_word_edits"]) - int(x["frozen_word_edits"]) for x in rows])
    nz = d_edits[d_edits != 0]
    signflip = {"n_nonzero_recordings": int(len(nz)), "total_abs_change": int(np.abs(nz).sum()),
                "net_change": int(nz.sum())}
    if len(nz) <= 22:
        bits = ((np.arange(1 << len(nz))[:, None] >> np.arange(len(nz))) & 1) * 2 - 1
        sums = bits @ np.abs(nz)
        signflip["exact_p_value"] = float(np.mean(np.abs(sums) >= abs(int(nz.sum()))))
        signflip["all_sums_odd"] = bool(np.all(sums % 2 != 0))
    clusters_seen = len({x.get("speaker_cluster") for x in rows if x.get("speaker_cluster")}) if any(x.get("speaker_cluster") for x in rows) else None
    return {
        "schema": "cohere_nano.padding_analysis_public.v2",
        "public_data_source": "analysis/data/per_recording_derived_metrics_sanitized.csv (v1.0.2; no speaker-cluster labels)",
        "n_recordings": n,
        "cohort": {"greek": sum(x["language"] == "el" for x in rows), "english": sum(x["language"] == "en" for x in rows),
                   "reference_words": int(sum(int(x["frozen_ref_words"]) for x in rows)),
                   "datasets": sorted({x["set"] for x in rows}),
                   "speaker_cluster_labels_in_public_csv": clusters_seen},
        "padding_fraction": {"mean": sum(pads) / n, "median": sorted(pads)[n // 2], "min": min(pads), "max": max(pads),
                             "valid_frames_mean": sum(valid) / n, "valid_frames_median": sorted(valid)[n // 2]},
        "region_mae": region_means,
        "identity_max_abs_residual_public_rounded": max_resid,
        "decomposition": {"frozen_to_g2": decomp("frozen", "g2"), "frozen_to_g4": decomp("frozen", "g4"), "g2_to_g4": decomp("g2", "g4")},
        "weighting_shares": weighting,
        "leave_one_recording_share_range_pct": [float(min(loro)), float(max(loro))],
        "leave_one_dataset_share_range_pct": [float(min(lodo)), float(max(lodo))],
        "recognition": rec,
        "paired_recognition": paired,
        "recording_equal_delta_wer_pp": rec_equal,
        "transcripts_changed_g4_vs_frozen": changed,
        "transcripts_changed_with_wer_tied": changed_tied,
        "canonical_bootstrap_wer_ci95_pp": wer_ci,
        "canonical_bootstrap_greek_macro_ci95_pp": gmacro_ci,
        "exact_signflip_wer": signflip,
        "not_reconstructible_from_public_csv": [
            "per-recording CER pooled totals (reference character counts absent)",
            "speaker-equal weighting and leave-one-speaker-cluster-out ranges for the real cohort (cluster labels withheld)",
            "cluster bootstrap CI for the real cohort (cluster labels withheld)",
            "recognition metrics by speaker cluster (cluster labels withheld)",
        ],
    }


def cluster_bootstrap_from_rows(rows, nboot=2000, seed=20261218):
    """Cluster bootstrap of pooled delta WER (pp) and leave-one-cluster-out range.

    Works on any table with columns cluster_id, ref_words, word_edits_frozen,
    word_edits_candidate. Used for the public synthetic fixture only.
    """
    clusters = sorted({r["cluster_id"] for r in rows})
    G = len(clusters)
    rw = np.array([float(r["ref_words"]) for r in rows])
    fr = np.array([float(r["word_edits_frozen"]) for r in rows])
    te = np.array([float(r["word_edits_candidate"]) for r in rows])
    cl = np.array([r["cluster_id"] for r in rows])
    c_rw = np.array([rw[cl == c].sum() for c in clusters])
    c_fr = np.array([fr[cl == c].sum() for c in clusters])
    c_te = np.array([te[cl == c].sum() for c in clusters])
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, G, size=(nboot, G))
    d = 100 * (c_te[pick].sum(1) - c_fr[pick].sum(1)) / c_rw[pick].sum(1)
    ci = [float(np.quantile(d, .025)), float(np.quantile(d, .975))]
    loo = []
    for c in clusters:
        keep = cl != c
        loo.append(100 * (te[keep].sum() - fr[keep].sum()) / rw[keep].sum())
    pooled = float(100 * (te.sum() - fr.sum()) / rw.sum())
    return {"n_recordings": len(rows), "n_clusters": G, "nboot": nboot, "seed": seed,
            "pooled_delta_wer_pp": pooled, "cluster_bootstrap_ci95_pp": ci,
            "leave_one_cluster_out_delta_wer_range_pp": [float(min(loo)), float(max(loo))]}


def check_synthetic():
    rows = list(csv.DictReader(open(SYN / "cluster_bootstrap_fixture.csv")))
    exp = json.loads((SYN / "EXPECTED_RESULTS.json").read_text())
    got = cluster_bootstrap_from_rows(rows, nboot=exp["nboot"], seed=exp["seed"])
    assert exp.get("synthetic") is True and exp.get("n_recordings") == 24
    assert got["n_clusters"] == exp["n_clusters"]
    assert abs(got["pooled_delta_wer_pp"] - exp["pooled_delta_wer_pp"]) < 1e-9
    assert all(abs(a - b) < 1e-9 for a, b in zip(got["cluster_bootstrap_ci95_pp"], exp["cluster_bootstrap_ci95_pp"]))
    assert all(abs(a - b) < 1e-9 for a, b in zip(got["leave_one_cluster_out_delta_wer_range_pp"], exp["leave_one_cluster_out_delta_wer_range_pp"]))
    return got


def run_checks(res):
    stored = json.loads((RES / "padding_decomposition.json").read_text())
    prim = stored["decomposition"]["primary_pair"]
    r = res["decomposition"]["frozen_to_g4"]
    assert abs(r["padded_share_pct"] / 100 - prim["padded_share_of_total"]) < 1e-8
    assert abs(r["valid_share_pct"] / 100 - prim["valid_share_of_total"]) < 1e-8
    assert abs(r["total_mae_reduction"] - prim["total_improvement"]) < 1e-8
    assert abs(res["region_mae"]["frozen"]["valid"]["recording_mean"] - 6.067358677906435) < 1e-6
    assert abs(res["region_mae"]["g4"]["valid"]["recording_mean"] - 5.596293707613213) < 1e-6
    assert res["region_mae"]["g4"]["valid"]["improved_count"] == 67
    assert res["region_mae"]["g4"]["valid"]["worsened_count"] == 29
    assert res["region_mae"]["g4"]["full"]["improved_count"] == 91
    assert res["identity_max_abs_residual_public_rounded"] < 1e-8
    g2 = res["decomposition"]["frozen_to_g2"]
    assert g2["valid_contribution"] < 0 and g2["padded_contribution"] > 0
    assert res["paired_recognition"]["g4_vs_frozen"]["wer_improved_tied_regressed"] == [9, 77, 10]
    assert abs(res["recognition"]["frozen"]["wer_pct"] - 7.302354) < 1e-5
    assert abs(res["recognition"]["g4"]["greek3_macro_wer_pct"] - 10.039011) < 1e-5
    assert res["transcripts_changed_g4_vs_frozen"] == 34
    assert res["transcripts_changed_with_wer_tied"] == 15
    assert abs(res["recording_equal_delta_wer_pp"] - 0.439360) < 1e-5
    # canonical bootstrap matches stored statistical validation
    stats = json.loads((RES / "recognition_statistical_validation.json").read_text())
    ci = stats["bootstrap_canonical_2000"]["wer"]["ci95"]
    assert all(abs(a - b) < 1e-9 for a, b in zip(res["canonical_bootstrap_wer_ci95_pp"], ci))
    gci = stats["bootstrap_canonical_2000"]["greek_macro"]["ci95"]
    assert all(abs(a - b) < 1e-9 for a, b in zip(res["canonical_bootstrap_greek_macro_ci95_pp"], gci))
    assert res["exact_signflip_wer"]["exact_p_value"] == 1.0
    assert res["exact_signflip_wer"]["n_nonzero_recordings"] == 19
    assert res["exact_signflip_wer"]["total_abs_change"] == 25
    assert res["exact_signflip_wer"]["all_sums_odd"] is True
    # stored aggregate-only cluster fields (cannot be recomputed without labels)
    assert abs(stats["cluster_bootstrap_2000"]["wer"]["ci95"][0] - (-0.870701045892731)) < 1e-9
    assert abs(stats["cluster_bootstrap_2000"]["wer"]["ci95"][1] - 0.8421913012520028) < 1e-9
    assert "per_cluster" not in stats["leave_one_speaker_cluster_out"]
    assert stats["leave_one_speaker_cluster_out"]["largest_cluster_summary"]["n_recordings"] == 15
    # public weighting / LOO values match stored aggregates
    w = stored["decomposition"]["by_weighting_mae_frozen_g4"]
    assert abs(res["weighting_shares"]["recording_equal"]["padded_share_pct"] / 100 - w["recording_equal"]["padded_share_of_total"]) < 1e-8
    assert abs(res["weighting_shares"]["language_equal"]["padded_share_pct"] / 100 - w["language_equal"]["padded_share_of_total"]) < 1e-8
    assert abs(res["weighting_shares"]["duration_feature_frames"]["padded_share_pct"] / 100 - w["duration_weighted_feature_frames"]["padded_share_of_total"]) < 1e-8
    assert abs(res["weighting_shares"]["valid_frame_weighted"]["padded_share_pct"] / 100 - w["valid_frame_weighted_full"]["padded_share_of_total"]) < 1e-8
    r_lo, r_hi = stored["decomposition"]["leave_one_out"]["leave_one_recording_out"]["padded_share_range"]
    assert abs(res["leave_one_recording_share_range_pct"][0] / 100 - r_lo) < 1e-8
    assert abs(res["leave_one_recording_share_range_pct"][1] / 100 - r_hi) < 1e-8
    d_lo, d_hi = stored["decomposition"]["leave_one_out"]["leave_one_dataset_out"]["padded_share_range"]
    assert abs(res["leave_one_dataset_share_range_pct"][0] / 100 - d_lo) < 1e-8
    assert abs(res["leave_one_dataset_share_range_pct"][1] / 100 - d_hi) < 1e-8
    syn = check_synthetic()
    assert abs(syn["pooled_delta_wer_pp"] - json.loads((SYN / "EXPECTED_RESULTS.json").read_text())["pooled_delta_wer_pp"]) < 1e-9
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default=None)
    ap.add_argument("--check", action="store_true", help="verify against stored sanitized results and synthetic fixture")
    args = ap.parse_args()
    res = calc(load_rows())
    text = json.dumps(res, indent=1, sort_keys=True) + "\n"
    if args.output:
        Path(args.output).write_text(text)
    if args.check:
        run_checks(res)
        print("padding reproduction OK (public-safe inputs + synthetic cluster fixture)")
    print(text)


if __name__ == "__main__":
    main()
