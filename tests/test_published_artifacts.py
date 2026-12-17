from __future__ import annotations

import csv
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "results/published_artifacts.json"
RECORDS = ROOT / "results/measurements/verified_benchmark_records.json"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
REV = "6292f6a4e9ab65372546d8f537eeb91dded5f3ad"


def _registry():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def _records():
    return json.loads(RECORDS.read_text(encoding="utf-8"))


def test_valid_sha256_format_and_full_identity():
    reg = _registry()
    arts = reg["artifacts"]
    assert len(arts) == 33
    for a in arts:
        assert HEX64.fullmatch(a["sha256"]), a["artifact_id"]
        assert isinstance(a["bytes"], int) and a["bytes"] > 0
        assert a["artifact_id"] and a["role"] and a["measurement_use"]
        assert a["relationship_to_historical_benchmark_artifacts"]
        assert isinstance(a["directly_used_for_reported_measurement"], bool)
        assert a["public_download_url"].startswith(
            "https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek/resolve/v1.1.0/"
        )
    for h in reg["historical_artifact_records"]:
        assert HEX64.fullmatch(h["sha256"])
    # Exact identity anchors for model and final toolkit artifacts
    by = {a["artifact_id"]: a for a in arts}
    assert by["standard_model_weights"]["sha256"] == "4c7cbf028ac1833d5984054a14ebdaa85d5b86c342f9a624746c120101d0f4bf"
    assert by["onnx_int4_encoder_graph"]["sha256"] == "1868b90b16e50e58120ce16fc96364eac37d53ac2789ed2709af3118f913cd8d"
    assert by["onnx_int4_encoder_external_data"]["sha256"] == "14724471598d8bc60e7a5b05f232de6177300d6725da98e42ff30eb1176f13ea"
    assert by["published_toolkit_wheel"]["sha256"] == "fa122f73cffbb4bace33a623695a0708e917951e51ffca97da5ee53b8d3df87d"
    assert by["published_toolkit_wheel"]["bytes"] == 2028460
    assert by["published_toolkit_sdist"]["sha256"] == "fbc782462830d92019491dd703fce58a7d70e7fdf88b27c2b610ce0d845d7921"
    assert by["published_toolkit_sdist"]["bytes"] == 2020458


def test_unique_paths_and_version_consistency():
    reg = _registry()
    paths = [a["public_relative_path"] for a in reg["artifacts"]]
    assert len(paths) == len(set(paths))
    assert "model.safetensors" in paths and "onnx/int4/encoder_q4.onnx.data" in paths
    assert reg["schema_version"] == "1.0"
    assert reg["publication_date"] == "2026-12-17"
    assert reg["repository"]["immutable_revision"] == REV
    assert reg["repository"]["model_release_version"] == "v1.1.0"
    assert reg["repository"]["toolkit_version"] == "1.2.0"
    assert reg["repository"]["prior_release"]["resolved_commit"] == "77c0c37ce5c5054470c7cd88f4c2eaf26d08281b"
    for a in reg["artifacts"]:
        assert a["release_version"] == "v1.1.0"
        assert a["immutable_revision"] == REV
        assert a["published"] is True


def test_historical_measurement_provenance_and_role_separation():
    reg = _registry()
    rec = _records()
    prov = rec["artifact_provenance"]
    assert "v1_1_artifacts" not in rec
    assert "toolkit_wheel_bytes" not in rec["storage"]
    staging = prov["intermediate_staging_artifacts"]["staging_2026_12_15_toolkit_1_2_0"]
    assert staging["published"] is False
    assert staging["used_for_reported_measurement"] is False
    assert staging["toolkit_wheel"]["bytes"] == 2008832
    assert staging["toolkit_wheel"]["sha256"].startswith("5b7f18cb")
    assert staging["toolkit_sdist"]["bytes"] == 2003713
    assert staging["toolkit_sdist"]["sha256"].startswith("c20ae28d")
    assert "NOTICE" in staging["superseded_reason"]
    hist = prov["original_benchmark_artifacts"]["public_v1_0_0_toolkit"]["toolkit_wheel"]
    assert hist["bytes"] == 1983714
    assert hist["sha256"] == "18acdb1af1ca8c2f211e339e2609eea144b71d486944d9f80e53b2ec14690979"
    assert "1.1.0" in hist["file"]
    fin = prov["final_published_artifacts"]["model_repository_v1_1_0"]
    assert fin["published"] is True and fin["immutable_revision"] == REV
    assert fin["toolkit_wheel"]["bytes"] == 2028460
    assert fin["toolkit_sdist"]["bytes"] == 2020458
    assert fin["used_for_reported_measurement"] is False
    # No staging hash may be promoted as a final artifact.
    final_hashes = {a["sha256"] for a in reg["artifacts"]}
    assert "5b7f18cb7026da549996b869117b1367b8f7ed023fd1e148183eb090fed2613a" not in final_hashes
    assert "c20ae28d42bad52581922bb19667d1d3eb15bfab8c616cbd940e7d58bd643664" not in final_hashes
    # Unit/round-trip of storage fields
    assert rec["storage"]["historical_benchmark_toolkit_wheel_1_1_0_bytes"] == 1983714
    assert rec["storage"]["published_v1_1_0_toolkit_wheel_bytes"] == 2028460
    outcomes = {a["artifact_id"]: a["directly_used_for_reported_measurement"] for a in reg["artifacts"]}
    assert outcomes["standard_model_weights"] is True
    assert outcomes["onnx_int4_encoder_graph"] is True
    assert outcomes["published_toolkit_wheel"] is False
    assert outcomes["published_toolkit_sdist"] is False


def test_generated_tables_reproducible_from_metadata(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("build_tables", ROOT / "benchmarks/build_tables.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "TABLES", tmp_path)
    mod.main()
    committed = sorted(p.name for p in (ROOT / "results/tables").glob("*.csv"))
    generated = sorted(p.name for p in tmp_path.glob("*.csv"))
    assert generated == committed and len(generated) >= 7
    for name in committed:
        assert (tmp_path / name).read_bytes() == (ROOT / "results/tables" / name).read_bytes(), name
    rows = {r["artifact"]: r for r in csv.DictReader((tmp_path / "storage.csv").open())}
    assert rows["historical_benchmark_toolkit_wheel"]["bytes"] == "1983714"
    assert rows["historical_benchmark_toolkit_wheel"]["release_status"] == "published_v1_0_0_historical"
    assert rows["intermediate_staging_toolkit_wheel"]["release_status"] == "unpublished_intermediate_staging"
    assert rows["intermediate_staging_toolkit_wheel"]["used_for_historical_measurement"] == "false"
    assert rows["published_toolkit_wheel"]["bytes"] == "2028460"
    assert rows["published_toolkit_wheel"]["sha256"].startswith("fa122f73")
    assert rows["published_toolkit_sdist"]["bytes"] == "2020458"
