from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_verified_records_and_tables_consistent():
    rec = json.loads((ROOT / "results/measurements/verified_benchmark_records.json").read_text())
    ver = json.loads((ROOT / "results/measurements/verification.json").read_text())
    assert rec["schema_version"] == 2 and ver["ok"] is True and ver["n_failed"] == 0
    rows = list(csv.DictReader(open(ROOT / "results/tables/matched450_recognition.csv", encoding="utf-8")))
    by = {r["config"]: r for r in rows}
    assert float(by["public_enhanced"]["greek_macro_wer_pct"]) == 9.3152
    assert float(by["int4"]["greek_macro_wer_pct"]) == 9.7599
    assert float(by["historical_w8a8_int8"]["greek_macro_wer_pct"]) == 11.5430
    assert len(list((ROOT / "results/tables").glob("*.csv"))) >= 7
    for name in ("matched450_recognition.csv", "full_historical_per_set.csv",
                 "performance_cpu_gpu.csv", "precision_900.csv", "multilingual_retention.csv",
                 "storage.csv", "historical_quantization_candidates.csv"):
        assert (ROOT / "results/tables" / name).is_file()
        assert len((ROOT / "results/tables" / name).read_text().splitlines()) >= 2


def test_figures_and_workflow_measurements_present():
    pngs = list((ROOT / "results/figures").glob("*.png"))
    assert len(pngs) >= 8
    for p in pngs:
        assert p.stat().st_size > 20_000 and p.with_suffix(".svg").exists()
    wf = json.loads((ROOT / "results/measurements/reproduction_workflow_result.json").read_text())
    assert wf["ok"] is True and wf["qdq_ort_parity"]["mismatches"] == 0
    assert wf["rotation"]["rotation_ok"] and wf["evaluation"]["ok"]
    clean = json.loads((ROOT / "results/measurements/clean_env_verification.json").read_text())
    assert clean["results"]["workflow_ok"] is True and clean["results"]["figures_regenerated"] == 8
    reg = json.loads((ROOT / "experiments/registry.json").read_text())
    ids = {e["id"] for e in reg["experiments"]}
    assert {"public-e2b-encoder-lora-r8", "public-onnx-int4", "t4_lora_r4_m05",
            "e6_q1c_best750_hostmeta", "p512d_kd5_all_m05"} <= ids
    for e in reg["experiments"]:
        for ev in e["evidence"]:
            assert (ROOT / ev).exists(), (e["id"], ev)


def test_no_private_paths_addresses_credentials_or_sdk_binaries():
    pat = re.compile(
        r"(" + "/" + r"home/|" + "/" + r"Users/|[A-Za-z]:\\\\|" + "/" + r"mnt/|100\.113\.\d+\.\d+|"
        r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b|"
        r"\b\d{1,3}(?:\.\d{1,3}){3}\b|"
        r"\brada" + r"xa\b|\bisbu" + r"tler\b|\bqcs" + r"6490\b|hf_[A-Za-z0-9]{10,}|api[_-]?key|password\s*=|token\s*=)",
        re.IGNORECASE,
    )
    forbidden_suffixes = {".wav", ".flac", ".mp3", ".onnx", ".bin", ".data", ".so", ".npy",
                          ".npz", ".whl", ".pdf", ".pt", ".safetensors"}
    for p in ROOT.rglob("*"):
        if not p.is_file() or any(part in {".git", ".pytest_cache", "__pycache__"} for part in p.parts):
            continue
        if "egg-info" in str(p):
            continue
        rel = str(p.relative_to(ROOT))
        if p.suffix.lower() == ".pdf" and (rel.startswith("paper/") or rel.startswith("historical/preprint_v1_1_1/") or rel.startswith("analysis/padding/figures/")):
            pass
        else:
            assert p.suffix.lower() not in forbidden_suffixes, f"forbidden binary/data file: {p}"
        if p.suffix.lower() in {".md", ".py", ".json", ".jsonl", ".csv", ".toml", ".cff", ".yaml", ".yml", ".txt", ".tex", ".bib"}:
            text = p.read_text(encoding="utf-8", errors="ignore")
            rel_p = str(p.relative_to(ROOT))
            if rel_p.startswith("paper/") or rel_p.startswith("historical/preprint_v1_1_1/"):
                text = re.sub(r"\b(?:rada" + r"xa|qcs" + r"6490)\b", "", text, flags=re.IGNORECASE)
            m = pat.search(text)
            assert not m, f"forbidden pattern {m.group(0)!r} in {p.relative_to(ROOT)}"
    # prohibited terms should not appear as distributed code/instructions
    for p in list((ROOT / "src").rglob("*.py")) + [ROOT / "README.md", ROOT / "METHODOLOGY.md"]:
        text = p.read_text(encoding="utf-8").lower()
        assert "ctx_qnn" not in text and "onnxruntime_qnn.libs" not in text
