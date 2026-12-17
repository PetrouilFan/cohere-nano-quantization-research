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
    failed = [c for c in checks if not c[1]]
    print(json.dumps({"checks": len(checks), "failed": len(failed),
                      "failures": [{"name": n, "detail": d} for n, ok, d in checks if not ok]}, indent=1))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
