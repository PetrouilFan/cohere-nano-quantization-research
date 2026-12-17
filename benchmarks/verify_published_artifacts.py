#!/usr/bin/env python3
"""Validate `results/published_artifacts.json` offline; optional live Hugging Face check.

Default execution is strictly offline and validates schema, SHA-256 format, full artifact
identity, unique public paths, version/tag consistency, historical-vs-published role
separation, and cross-consistency with `results/measurements/verified_benchmark_records.json`.
`--remote` additionally queries the public Hugging Face API for immutable revision
`v1.1.0` and compares path, byte size and SHA-256/LFS OID. Network is never used by pytest.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "results/published_artifacts.json"
RECORDS = ROOT / "results/measurements/verified_benchmark_records.json"
REV = "6292f6a4e9ab65372546d8f537eeb91dded5f3ad"
TAG = "v1.1.0"
REPO = "Petrouil/cohere-transcribe-2.0-nano-greek"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def validate(registry_path: Path = REGISTRY, records_path: Path = RECORDS) -> tuple[list[str], dict]:
    failures: list[str] = []
    reg = json.loads(registry_path.read_text(encoding="utf-8"))
    rec = json.loads(records_path.read_text(encoding="utf-8"))
    repo = reg.get("repository", {})
    if reg.get("schema_version") != "1.0":
        failures.append("registry schema_version != 1.0")
    if reg.get("publication_date") != "2026-12-17":
        failures.append("publication_date != 2026-12-17")
    if repo.get("repository_id") != REPO or repo.get("immutable_revision") != REV:
        failures.append("repository identifier/revision mismatch")
    if repo.get("release_tag") != TAG or repo.get("model_release_version") != TAG:
        failures.append("release/model version mismatch")
    if repo.get("toolkit_version") != "1.2.0":
        failures.append("toolkit version mismatch")
    if repo.get("prior_release", {}).get("resolved_commit") != "77c0c37ce5c5054470c7cd88f4c2eaf26d08281b":
        failures.append("prior release anchor mismatch")
    arts = reg.get("artifacts", [])
    if len(arts) < 20:
        failures.append("fewer than 20 published artifacts listed")
    seen_ids, seen_paths = set(), set()
    ids = set()
    for a in arts:
        aid = a.get("artifact_id", "")
        path = a.get("public_relative_path", "")
        if not aid or aid in seen_ids:
            failures.append(f"missing/duplicate artifact_id: {aid!r}")
        seen_ids.add(aid)
        ids.add(aid)
        if not path or path.startswith("/") or ".." in Path(path).parts or path in seen_paths:
            failures.append(f"invalid or duplicate public_relative_path: {path!r}")
        seen_paths.add(path)
        if not isinstance(a.get("bytes"), int) or a["bytes"] <= 0:
            failures.append(f"invalid bytes for {aid}")
        if not HEX64.fullmatch(a.get("sha256", "")):
            failures.append(f"invalid sha256 for {aid}")
        if not a.get("role") or not a.get("measurement_use") or not a.get("relationship_to_historical_benchmark_artifacts"):
            failures.append(f"incomplete identity/role provenance for {aid}")
        if not isinstance(a.get("directly_used_for_reported_measurement"), bool):
            failures.append(f"non-boolean measurement flag for {aid}")
        if a.get("release_version") != TAG or a.get("immutable_revision") != REV or a.get("published") is not True:
            failures.append(f"version/revision/published mismatch for {aid}")
        expected_url = f"https://huggingface.co/{REPO}/resolve/{TAG}/"
        if not a.get("public_download_url", "").startswith(expected_url):
            failures.append(f"bad download URL for {aid}")
    for required in ("standard_model_weights", "published_toolkit_wheel", "published_toolkit_sdist",
                     "onnx_int4_encoder_graph", "onnx_int4_encoder_external_data",
                     "onnx_int4_decoder_graph", "onnx_int4_decoder_external_data",
                     "onnx_int4_cache_init_graph", "onnx_int4_cache_init_external_data",
                     "published_model_artifact_manifest", "published_model_checksum_manifest",
                     "tokenizer_vocabulary", "processor_config"):
        if required not in ids:
            failures.append(f"missing required artifact: {required}")
    prov = rec.get("artifact_provenance", {})
    if prov.get("provenance_schema") != "phase5_20.artifact_provenance.v1":
        failures.append("record provenance schema mismatch")
    if "v1_1_artifacts" in rec:
        failures.append("ambiguous legacy key v1_1_artifacts still present")
    if "toolkit_wheel_bytes" in rec.get("storage", {}):
        failures.append("ambiguous storage.toolkit_wheel_bytes present")
    stg = prov.get("intermediate_staging_artifacts", {}).get("staging_2026_12_15_toolkit_1_2_0", {})
    if stg.get("published") is not False or stg.get("used_for_reported_measurement") is not False:
        failures.append("staging artifact not clearly separated")
    if stg.get("toolkit_wheel", {}).get("bytes") != 2008832 or stg.get("toolkit_sdist", {}).get("bytes") != 2003713:
        failures.append("staging measurements were not preserved")
    if stg.get("toolkit_wheel", {}).get("sha256") != "5b7f18cb7026da549996b869117b1367b8f7ed023fd1e148183eb090fed2613a":
        failures.append("staging wheel hash changed")
    if stg.get("toolkit_sdist", {}).get("sha256") != "c20ae28d42bad52581922bb19667d1d3eb15bfab8c616cbd940e7d58bd643664":
        failures.append("staging sdist hash changed")
    fin = prov.get("final_published_artifacts", {}).get("model_repository_v1_1_0", {})
    if fin.get("immutable_revision") != REV or fin.get("published") is not True:
        failures.append("final artifact record mismatch")
    if fin.get("toolkit_wheel", {}).get("sha256") != "fa122f73cffbb4bace33a623695a0708e917951e51ffca97da5ee53b8d3df87d" or fin.get("toolkit_wheel", {}).get("bytes") != 2028460:
        failures.append("final wheel mismatch")
    if fin.get("toolkit_sdist", {}).get("sha256") != "fbc782462830d92019491dd703fce58a7d70e7fdf88b27c2b610ce0d845d7921" or fin.get("toolkit_sdist", {}).get("bytes") != 2020458:
        failures.append("final sdist mismatch")
    hist = prov.get("original_benchmark_artifacts", {}).get("public_v1_0_0_toolkit", {}).get("toolkit_wheel", {})
    if hist.get("bytes") != 1983714 or hist.get("sha256") != "18acdb1af1ca8c2f211e339e2609eea144b71d486944d9f80e53b2ec14690979":
        failures.append("historical benchmark wheel provenance mismatch")
    for a in reg.get("historical_artifact_records", []):
        if a.get("classification") not in {"original_benchmark_artifact", "intermediate_staging_artifact"}:
            failures.append(f"bad historical classification: {a.get('artifact_id')}")
        if not HEX64.fullmatch(a.get("sha256", "")):
            failures.append(f"bad historical sha256: {a.get('artifact_id')}")
        if a.get("classification") == "intermediate_staging_artifact" and (a.get("published") is not False or a.get("directly_used_for_reported_measurement") is not False):
            failures.append(f"staging historical record not excluded: {a.get('artifact_id')}")
    summary = {
        "offline_ok": not failures, "failures": failures, "published_artifacts": len(arts),
        "immutable_revision": REV, "tag": TAG,
    }
    return failures, summary


def remote_verify(reg: dict, timeout: int = 60) -> dict:
    """Optional live verification against HF API tree at immutable v1.1.0."""
    url = (f"https://huggingface.co/api/models/{REPO}/tree/{TAG}?"
           + urllib.parse.urlencode({"recursive": "true"}))
    req = urllib.request.Request(url, headers={"User-Agent": "artifact-provenance-check/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        tree = json.load(r)
    remote = {e["path"]: e for e in tree}
    rows = []
    for a in reg["artifacts"]:
        path = a["public_relative_path"]
        e = remote.get(path)
        if e is None:
            rows.append({"path": path, "ok": False, "reason": "not found remotely"})
            continue
        size_ok = e.get("size") == a["bytes"]
        lfs = (e.get("lfs") or {}).get("oid")
        # LFS content is verified by the Hub LFS oid (SHA-256) without downloading
        # gigabytes. Small regular files are fetched from the immutable tag and hashed.
        if lfs:
            hash_ok = (lfs == a["sha256"])
        else:
            raw_url = f"https://huggingface.co/{REPO}/resolve/{TAG}/{urllib.parse.quote(path)}"
            req = urllib.request.Request(raw_url, headers={"User-Agent": "artifact-provenance-check/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=timeout) as rr:
                    import hashlib
                    hash_ok = hashlib.sha256(rr.read()).hexdigest() == a["sha256"]
            except Exception:
                hash_ok = False
        rows.append({"path": path, "ok": bool(size_ok and hash_ok), "bytes_remote": e.get("size"),
                     "lfs_oid": lfs, "size_ok": size_ok, "content_hash_ok": hash_ok})
    return {"remote_tree_entries": len(tree), "checked": len(rows),
            "ok": all(x["ok"] for x in rows), "failures": [x for x in rows if not x["ok"]]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--remote", action="store_true", help="also verify against live HF API")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    failures, summary = validate()
    if args.remote:
        reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
        summary["remote"] = remote_verify(reg)
        if not summary["remote"]["ok"]:
            failures.append("remote verification failed")
        summary["offline_ok"] = not failures
    if args.json:
        print(json.dumps(summary, indent=1))
    else:
        print("offline checks:", "PASS" if not failures else "FAIL", f"({summary['published_artifacts']} artifacts)")
        if args.remote:
            print("remote check:", "PASS" if summary["remote"]["ok"] else "FAIL",
                  f"({summary['remote']['checked']} artifacts)")
        for f in failures[:20]:
            print("FAIL:", f)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
