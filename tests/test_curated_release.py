from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_quickstart_example_runs_without_private_files(tmp_path):
    out = tmp_path / "quickstart_result.json"
    proc = subprocess.run(
        [sys.executable, str(ROOT / "examples/quickstart.py"), "--output", str(out)],
        cwd=ROOT, capture_output=True, text=True, timeout=120,
    )
    assert proc.returncode == 0, proc.stderr
    assert "Quickstart OK" in proc.stdout
    res = json.loads(out.read_text())
    assert res["ok"] is True and res["synthetic_only"] is True
    for key in ("qdq", "rotation", "quantization", "metrics", "published_table"):
        assert res[key]["ok"] is True, key


def test_public_evidence_index_and_claim_matrix_consistent():
    idx = list(csv.DictReader((ROOT / "results/measurements/PUBLIC_EVIDENCE_INDEX.csv").open()))
    assert len(idx) == 18
    by = {r["claim_id"]: r for r in idx}
    assert "9.3152" in by["P01"]["value"] and "9.7599" in by["P01"]["value"] and "10.4385" in by["P01"]["value"]
    assert "11.8465" in by["P02"]["value"] and "12.3851" in by["P02"]["value"]
    assert "11.9546" in by["P03"]["value"] and "12.5315" in by["P03"]["value"]
    assert "8.3227" in by["P06"]["value"] and "8.2648" in by["P06"]["value"]
    assert "218/383" in by["P11"]["value"]
    assert "470/470" in by["P17"]["value"] and "77.570" in by["P17"]["value"] and "70.9" in by["P17"]["value"]
    for r in idx:
        for artifact in [a.strip() for a in r["public_artifact"].split(";")]:
            assert (ROOT / artifact).exists(), (r["claim_id"], artifact)
    claims = list(csv.DictReader((ROOT / "results/measurements/CLAIM_EVIDENCE_MATRIX.csv").open()))
    assert len(claims) == 71
    assert (ROOT / "historical/preprint_v1_1_1/CLAIM_EVIDENCE_MATRIX.csv").read_bytes() == \
        (ROOT / "results/measurements/CLAIM_EVIDENCE_MATRIX.csv").read_bytes()
    c13 = next(c for c in claims if c["claim_id"] == "C13")
    assert c13["status"].startswith("Historical Phase 5.12 only")
    # Curated claims JSON must equal the curated CSV content exactly (all 9 columns, 71 rows).
    claims_json = json.loads((ROOT / "results/measurements/phase5_17_claims.json").read_text(encoding="utf-8"))
    assert claims_json["public_curated"] is True
    assert len(claims_json["claims"]) == 71
    csv_fields = list(claims[0].keys())
    assert csv_fields == ["claim_id", "claim", "manuscript_section", "evidence_experiment_ids",
                          "value", "uncertainty_or_test", "status", "caveats", "raw_evidence_path"]
    assert claims_json["claims"] == [{k: c[k] for k in csv_fields} for c in claims]
    c05j = next(c for c in claims_json["claims"] if c["claim_id"] == "C05")
    assert "valid paired sign-flip p=.756" in c05j["uncertainty_or_test"]
    assert "p=.756" in c05j["uncertainty_or_test"] and "p=.569" in c05j["uncertainty_or_test"]
    c13j = next(c for c in claims_json["claims"] if c["claim_id"] == "C13")
    assert c13j["status"].startswith("Historical Phase 5.12 only")
    c63j = next(c for c in claims_json["claims"] if c["claim_id"] == "C63")
    assert "70.9" in c63j["value"] and "peak_RSS_kB=2020124" in c63j["value"] and "FD_max=38" in c63j["value"]
    assert "77.57 C is the hottest all-zone sensor (UFS)" in c63j["caveats"]
    assert "SoC max 70.9 C" in c63j["caveats"]


def test_phase517_verifier_and_authoritative_docs():
    proc = subprocess.run([sys.executable, str(ROOT / "benchmarks/verify_phase517_aggregates.py")],
                          cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    summary = json.loads(proc.stdout)
    assert summary["failed"] == 0 and summary["checks"] >= 60
    decisions = (ROOT / "historical/CURRENT_DECISIONS.md").read_text()
    for term in ("Final B", "N2", "G2", "T4", "C3", "D2", "H1", "S438", "Basic"):
        assert term in decisions
    for doc in ("historical/phases/PHASE_5_14_STATUS.md", "historical/phases/PHASE_5_17_STATUS.md"):
        assert "Dated historical record" in (ROOT / doc).read_text()[:500]
    for doc in ("docs/CHRONOLOGY.md", "docs/HISTORICAL_IDS.md", "docs/EVIDENCE_INDEX.md",
                "docs/EVIDENCE_ERRATA.md", "examples/README.md"):
        assert (ROOT / doc).stat().st_size > 500


def test_phase517_experiment_database_clean_and_count():
    lines = (ROOT / "results/measurements/phase5_17_experiment_database.jsonl").read_text().splitlines()
    assert len(lines) == 161
    for line in lines:
        row = json.loads(line)
        assert "id" in row and "conclusion" in row
    assert all(("is" + "butler") not in line for line in lines)
