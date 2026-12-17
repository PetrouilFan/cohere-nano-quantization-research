#!/usr/bin/env python3
"""Self-contained verification of staging benchmarks/records.json and verification.json."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RECORDS = ROOT / "results/measurements/verified_benchmark_records.json"
VERIFICATION = ROOT / "results/measurements/verification.json"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", type=Path, default=DEFAULT_RECORDS)
    args = ap.parse_args()
    rec = json.loads(args.records.read_text(encoding="utf-8"))
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    check("schema", rec.get("schema_version") == 2, str(rec.get("schema_version")))
    m = rec["recognition"]["matched_450"]
    v = rec["recognition"]["variants_450"]
    rows = dict(m)
    rows["fast_decoder"] = v["fast_decoder"]
    rows["int4"] = v["int4"]
    expect = {"cohere_2b": 6.06, "public_enhanced": 9.32, "fast_decoder": 9.32,
              "int4": 9.76, "original_nano": 10.44}
    for key, row in rows.items():
        per = row["per_set"]
        check(f"matched_{key}_n", row["n"] == 450 and set(per) == {"voxforge_test", "commonvoice_test", "fleurs_test"}
              and all(d["n"] == 150 for d in per.values()))
        macro = sum(d["wer"] for d in per.values()) / 3.0
        check(f"matched_{key}_macro", abs(macro - row["wer"]) < 1e-12)
        pooled = sum(d["substitutions"] + d["deletions"] + d["insertions"] for d in per.values()) / sum(d["reference_words"] for d in per.values())
        check(f"matched_{key}_pooled", abs(pooled - row["pooled_wer"]) < 1e-12)
        if key in expect:
            check(f"matched_{key}_headline", abs(100 * macro - expect[key]) < 0.005)
    hist = rec["historical_match450_reference"]["historical_w8a8_int8"]
    hist_macro = sum(d["wer"] for d in hist["per_set"].values()) / 3.0
    check("hist_macro_11_5430", abs(100 * hist_macro - 11.5430) < 0.0005 and abs(hist_macro - hist["wer"]) < 1e-12)
    check("matched_duration_correction", abs(rec["cohort_corrections"]["matched_450_duration_h"] - 1.0523701746346688) < 1e-9)
    full = rec["recognition"]["full_historical"]
    for key in ("original_nano", "public_enhanced", "fast_decoder", "int4"):
        row = full[key]
        gm = sum(row["per_set"][s]["wer"] for s in ("stoma_test", "voxforge_test", "commonvoice_test", "fleurs_test")) / 4.0
        check(f"full_{key}_greek_macro", abs(gm - row["greek_mean_4_macro"]) < 1e-12)
    check("storage", rec["storage"]["int4_complete_bytes"] == 487807044 and rec["storage"]["standard_complete_bytes"] == 915556427)
    for dev in ("cpu", "gpu"):
        check(f"perf_{dev}_baseline", rec["performance"][dev]["original_nano"]["relative_speed"] == 1.0)
    check("multilingual", len(rec["multilingual"]["languages"]) == 14)
    ver = rec.get("sources", {})
    check("verification_record_present", VERIFICATION.exists())
    if VERIFICATION.exists():
        vj = json.loads(VERIFICATION.read_text())
        check("verification_record_ok", vj.get("ok") is True and vj.get("n_failed") == 0)
    # Artifact metadata provenance separation (Phase 5.20)
    pub_path = ROOT / "results/published_artifacts.json"
    check("published_artifacts_registry_present", pub_path.exists())
    if pub_path.exists():
        pub = json.loads(pub_path.read_text())
        arts = pub.get("artifacts", [])
        paths = [a.get("public_relative_path") for a in arts]
        import re as _re
        check("published_artifact_schema",
              pub.get("schema_version") == "1.0"
              and pub.get("repository", {}).get("immutable_revision") == "6292f6a4e9ab65372546d8f537eeb91dded5f3ad"
              and pub.get("repository", {}).get("release_tag") == "v1.1.0")
        check("published_artifact_paths_unique", len(paths) == len(set(paths)) and len(paths) >= 20)
        check("published_artifact_hash_format_and_identity",
              all(isinstance(a.get("bytes"), int) and a["bytes"] > 0
                  and _re.fullmatch(r"[0-9a-f]{64}", a.get("sha256", ""))
                  and a.get("artifact_id") and a.get("role")
                  and a.get("public_download_url", "").startswith("https://huggingface.co/")
                  and a.get("immutable_revision") == "6292f6a4e9ab65372546d8f537eeb91dded5f3ad"
                  for a in arts))
        by_id = {a["artifact_id"]: a for a in arts}
        prov = rec.get("artifact_provenance", {})
        stg = prov.get("intermediate_staging_artifacts", {}).get("staging_2026_12_15_toolkit_1_2_0", {})
        final = prov.get("final_published_artifacts", {}).get("model_repository_v1_1_0", {})
        check("artifact_role_separation",
              stg.get("published") is False
              and stg.get("toolkit_wheel", {}).get("sha256") == "5b7f18cb7026da549996b869117b1367b8f7ed023fd1e148183eb090fed2613a"
              and stg.get("toolkit_sdist", {}).get("sha256") == "c20ae28d42bad52581922bb19667d1d3eb15bfab8c616cbd940e7d58bd643664"
              and final.get("published") is True
              and "v1_1_artifacts" not in rec)
        check("published_toolkit_matches_registry",
              by_id["published_toolkit_wheel"]["bytes"] == 2028460
              and by_id["published_toolkit_wheel"]["sha256"] == "fa122f73cffbb4bace33a623695a0708e917951e51ffca97da5ee53b8d3df87d"
              and by_id["published_toolkit_sdist"]["bytes"] == 2020458
              and by_id["published_toolkit_sdist"]["sha256"] == "fbc782462830d92019491dd703fce58a7d70e7fdf88b27c2b610ce0d845d7921"
              and final.get("toolkit_wheel", {}).get("sha256") == by_id["published_toolkit_wheel"]["sha256"]
              and final.get("toolkit_sdist", {}).get("sha256") == by_id["published_toolkit_sdist"]["sha256"])
        check("historical_benchmark_wheel_separated",
              prov.get("original_benchmark_artifacts", {}).get("public_v1_0_0_toolkit", {}).get("toolkit_wheel", {}).get("bytes") == 1983714
              and prov.get("original_benchmark_artifacts", {}).get("public_v1_0_0_toolkit", {}).get("toolkit_wheel", {}).get("sha256") == "18acdb1af1ca8c2f211e339e2609eea144b71d486944d9f80e53b2ec14690979"
              and rec["storage"].get("historical_benchmark_toolkit_wheel_1_1_0_bytes") == 1983714
              and "toolkit_wheel_bytes" not in rec["storage"])
    failed = [c for c in checks if not c[1]]
    print(json.dumps({"checks": len(checks), "failed": len(failed),
                      "failures": [{"name": n, "detail": d} for n, ok, d in checks if not ok]}, indent=1))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
