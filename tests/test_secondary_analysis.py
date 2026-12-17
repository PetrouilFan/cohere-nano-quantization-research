import csv, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def test_sanitized_derived_table_schema_and_counts():
    p = ROOT / "analysis/data/per_recording_derived_metrics_sanitized.csv"
    rows = list(csv.DictReader(p.open()))
    assert len(rows) == 96
    assert sum(r["language"] == "el" for r in rows) == 72
    assert sum(r["language"] == "en" for r in rows) == 24
    assert sum(r["split"] == "B32" for r in rows) == 32
    assert sum(r["split"] == "C64" for r in rows) == 64
    forbidden = {"speaker", "participant_or_source_id", "reference", "hypothesis", "tokens", "audio"}
    assert forbidden.isdisjoint(rows[0].keys())
    assert all(len(r["frozen_mae"]) > 0 for r in rows)

def test_public_results_report_no_private_paths():
    for p in sorted((ROOT / "analysis/results").glob("*.json")):
        text = p.read_text()
        private_markers = ["/" + "home" + "/", "/" + "mnt" + "/", "Ultro" + "n"]
        assert not any(m in text for m in private_markers), p

def test_secondary_analysis_reproduces_offline():
    out = subprocess.check_output([sys.executable, str(ROOT / "analysis/scripts/reproduce_secondary_analysis.py")], text=True)
    res = json.loads(out)
    assert res["validation"]["all_ok"] is True
    assert res["g4_pair"]["wer_improved"] == 9
    assert res["g4_pair"]["wer_regressed"] == 10
    assert res["g4_pair"]["wer_tied"] == 77
    assert res["g4_pair"]["mae_improved"] == 91
    assert abs(res["aggregate_wer_pct"]["g4"] - 7.242004) < 1e-5
    assert abs(res["within_frozen"]["mae_vs_wer_spearman"] - (-0.015826209588014138)) < 1e-9
