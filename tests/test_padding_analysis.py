"""Tests for the public-safe padding-aware package (no private artifacts required)."""
import csv, importlib.util, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "analysis" / "padding"
DATA = ROOT / "analysis" / "data" / "per_recording_derived_metrics_sanitized.csv"


def _load_script():
    p = PKG / "scripts" / "reproduce_padding_analysis.py"
    spec = importlib.util.spec_from_file_location("reproduce_padding_analysis", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_public_package_excludes_cluster_labelled_records():
    # The detailed per-recording table with speaker-cluster labels is intentionally withheld.
    assert not (PKG / "valid_frame_metrics.csv").exists()
    assert not (PKG / "SPEAKER_CLUSTER_RELEASE_RISK.md").exists()
    with open(DATA, newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 96 and len(rows[0]) == 81
    cols = set(rows[0])
    assert not any("speaker" in c.lower() for c in cols)
    assert not any(any(x in c.lower() for x in ("text_sha", "hostname", "_path", "raw_")) for c in cols)
    assert {"valid_frames", "padding_fraction", "frozen_valid_mae", "g4_valid_mae", "transcript_changed_g4"} <= cols
    assert sum(int(r["valid_frames"]) for r in rows) == 9113
    # No identifier or private-path leakage in the public padding results/figures/scripts.
    bad_roots = "/" + "home/" + "|" + "/" + "mnt/"
    patterns = [re.compile(r"\b[BC]_\d{3}\b"), re.compile(r"\bS\d{2}\b"),
                re.compile(bad_roots + r"|private_speaker|original_speaker")]
    allowed = {"padding_distribution.json"}  # its note mentions historical short-context buckets S64/S128/S256
    for p in sorted((PKG / "results").glob("*")):
        if p.name == "initializer_diff_summary.csv":
            continue
        txt = p.read_text(errors="ignore")
        for pat in patterns:
            m = pat.search(txt)
            if m and p.name not in allowed:
                raise AssertionError(f"{p.name}: forbidden match {m.group(0)!r}")
    for p in sorted((PKG / "scripts").glob("*.py")):
        txt = p.read_text()
        assert ("/" + "home/") not in txt and ("/" + "mnt/") not in txt, p.name
    for p in sorted((PKG / "synthetic").glob("*")):
        if p.suffix == ".csv":
            with open(p, newline="") as f:
                srows = list(csv.DictReader(f))
            assert len(srows) == 24
            assert all(r["synthetic_record"].startswith("SYN_") for r in srows)
            assert all(r["cluster_id"].startswith("SYN_C") for r in srows)
    exp = json.loads((PKG / "synthetic" / "EXPECTED_RESULTS.json").read_text())
    assert exp["synthetic"] is True and exp["n_recordings"] == 24 and exp["n_clusters"] == 11


def test_reproduction_matches_stored_results():
    mod = _load_script()
    res = mod.calc(mod.load_rows())
    stored = json.loads((PKG / "results" / "padding_decomposition.json").read_text())
    prim = stored["decomposition"]["primary_pair"]
    r = res["decomposition"]["frozen_to_g4"]
    assert abs(r["padded_share_pct"] / 100 - prim["padded_share_of_total"]) < 1e-7
    assert abs(r["valid_share_pct"] / 100 - prim["valid_share_of_total"]) < 1e-7
    assert abs(r["total_mae_reduction"] - prim["total_improvement"]) < 1e-7
    assert res["identity_max_abs_residual_public_rounded"] < 1e-8
    g2 = res["decomposition"]["frozen_to_g2"]
    assert g2["valid_contribution"] < 0 and g2["padded_contribution"] > 0
    assert res["region_mae"]["g4"]["valid"]["improved_count"] == 67
    assert res["region_mae"]["g4"]["valid"]["worsened_count"] == 29
    assert res["region_mae"]["g4"]["full"]["improved_count"] == 91
    assert res["paired_recognition"]["g4_vs_frozen"]["wer_improved_tied_regressed"] == [9, 77, 10]
    assert abs(res["recognition"]["frozen"]["wer_pct"] - 7.302354) < 1e-5
    assert abs(res["recognition"]["g4"]["greek3_macro_wer_pct"] - 10.039011) < 1e-5
    assert res["exact_signflip_wer"]["exact_p_value"] == 1.0
    assert res["exact_signflip_wer"]["total_abs_change"] == 25
    assert res["exact_signflip_wer"]["all_sums_odd"] is True
    assert mod.run_checks(res) is True
    syn = mod.check_synthetic()
    assert syn["cluster_bootstrap_ci95_pp"][0] < syn["pooled_delta_wer_pp"] < syn["cluster_bootstrap_ci95_pp"][1]


def test_public_aggregate_json_has_no_removed_cluster_fields():
    dec_top = json.loads((PKG / "results" / "padding_decomposition.json").read_text())
    dec = dec_top["decomposition"]
    assert "top_padded_positive_fids" not in dec["cancellation"]
    assert "top_valid_negative_fids" not in dec["cancellation"]
    lc = dec["leave_one_out"]["leave_one_speaker_cluster_out"]
    assert "per_cluster" not in lc and "padded_share_min_cluster" not in lc
    assert "padded_share_min_fid" not in dec["leave_one_out"]["leave_one_recording_out"]
    st = json.loads((PKG / "results" / "recognition_statistical_validation.json").read_text())
    assert "fid_min" not in st["leave_one_out"] and "C_030_delta_wer_pp" not in st["leave_one_out"]
    assert "per_cluster" not in st["leave_one_speaker_cluster_out"]
    assert "cluster" not in st["leave_one_speaker_cluster_out"]["largest_cluster_summary"]
    assert "agent_b_stored" not in st["cluster_reproduction"]
    assert "public_release_note" in dec_top and "public_release_note" in st


def test_padding_figures_exist_and_regenerate(tmp_path):
    names = ["fig1_tensor_regions", "fig2_padding_distribution", "fig3_region_error",
             "fig4_decomposition", "fig5_paired_changes", "fig6_sensitivity_precision",
             "fig7_within_runtime"]
    figdir = PKG / "figures"
    for n in names:
        for ext in (".pdf", ".png", ".svg"):
            p = figdir / f"{n}{ext}"
            assert p.is_file() and p.stat().st_size > 1000, p
        assert (figdir / f"{n}.pdf").read_bytes()[:4] == b"%PDF"
        assert b"<svg" in (figdir / f"{n}.svg").read_bytes()
        assert (ROOT / "historical" / "preprint_v1_1_1" / "preprint_figures" / f"{n}.pdf").read_bytes() == (figdir / f"{n}.pdf").read_bytes()
    out = tmp_path / "figs"
    subprocess.run([sys.executable, str(PKG / "scripts" / "make_padding_figures.py"), "--out-dir", str(out)],
                   check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    produced = sorted(p.name for p in out.iterdir())
    assert produced == sorted(f"{n}{ext}" for n in names for ext in (".pdf", ".png", ".svg"))
