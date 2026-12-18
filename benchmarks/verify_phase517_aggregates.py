#!/usr/bin/env python3
"""Self-contained consistency checks for curated Phase 5.14/5.17 aggregate artifacts.

Reads only files in this repository; requires no private data. Verifies key narrative numbers
against the aggregate records copied into results/ and checks that historical errata/conflicting
values are not presented as current claims in the public evidence index.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def close(a, b, tol=1e-6):
    return abs(float(a) - float(b)) <= tol


def main() -> None:
    checks = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    rec = json.loads((ROOT / "results/measurements/verified_benchmark_records.json").read_text())
    m450 = rec["recognition"]["matched_450"]
    v450 = rec["recognition"]["variants_450"]
    fh = rec["recognition"]["full_historical"]
    check("matched450_enhanced_macro_9.3152", close(100 * m450["public_enhanced"]["wer"], 9.3152, 5e-4))
    check("matched450_fastdecoder_macro_9.3152", close(100 * v450["fast_decoder"]["wer"], 9.3152, 5e-4))
    check("matched450_int4_macro_9.7599", close(100 * v450["int4"]["wer"], 9.7599, 5e-4))
    check("matched450_original_macro_10.4385", close(100 * m450["original_nano"]["wer"], 10.4385, 5e-4))
    check("matched450_enhanced_pooled_8.7397", close(100 * m450["public_enhanced"]["pooled_wer"], 8.7397, 5e-4))
    check("full_historical_greek4_8.4378_9.2901",
          close(100 * fh["public_enhanced"]["greek_mean_4_macro"], 8.4378, 5e-4)
          and close(100 * fh["original_nano"]["greek_mean_4_macro"], 9.2901, 5e-4))
    check("full_historical_no_stoma_9.4402", close(100 * fh["public_enhanced"]["greek_no_stoma_macro"], 9.4402, 5e-4))
    check("full_historical_int4_8.6268", close(100 * fh["int4"]["greek_mean_4_macro"], 8.6268, 5e-4))
    p992 = rec["research_evaluations"]["combined_992_decoder_profiles_research"]
    check("combined992_h5_pooled_8.3227", close(100 * p992["basic"]["pooled_wer"], 8.3227, 5e-4))
    check("combined992_h5_greek4_10.8304", close(100 * p992["basic"]["greek_macro_wer"], 10.8304, 5e-4))
    check("combined992_extended_pooled_8.2475", close(100 * p992["extended"]["pooled_wer"], 8.2475, 5e-4))

    p14 = json.loads((ROOT / "results/measurements/phase5_14_physical_summary.json").read_text())
    mb = p14["matched450_physical"]["physical_basic"]
    me = p14["matched450_physical"]["physical_extended_all"]
    check("physical_matched450_basic_11.8465_12.3851_3.6955",
          close(mb["wer_pct"], 11.8465) and close(mb["greek3_macro_pct"], 12.3851) and close(mb["cer_pct"], 3.6955))
    check("physical_matched450_basic_families",
          close(mb["families_wer_pct"]["commonvoice"], 13.8568)
          and close(mb["families_wer_pct"]["fleurs"], 10.7447)
          and close(mb["families_wer_pct"]["voxforge"], 12.5538))
    check("physical_matched450_extended_11.9546_12.5315_3.6955",
          close(me["wer_pct"], 11.9546) and close(me["greek3_macro_pct"], 12.5315) and close(me["cer_pct"], 3.6955))
    pb = p14["matched450_physical"]["physical_basic_minus_desktop_basic"]
    check("physical_basic_desktop_delta_ci",
          close(pb["pooled_pp"], 0.3782, 5e-4) and close(pb["pooled_ci95_pp"][0], -0.1609, 5e-4)
          and close(pb["pooled_ci95_pp"][1], 0.8921, 5e-4))
    check("phase514_ratings", p14["classifications"]["N"].startswith("N-C")
          and p14["classifications"]["Q"].startswith("Q-B")
          and p14["classifications"]["C"].startswith("C-C")
          and p14["classifications"]["D"].startswith("D-B")
          and p14["classifications"]["L"].startswith("L-C"))
    perf = p14["performance_final"]
    check("encoder_8.91x_board_set", close(perf["load_memory"]["board_set_speedup"], 8.91)
          and close(perf["load_memory"]["board_set_qnn_vs_cpu_s"][0], 0.658)
          and close(perf["load_memory"]["board_set_qnn_vs_cpu_s"][1], 5.87))
    check("paired_12item_3.74x_5.87x", close(perf["extended_vs_basic_same12"]["total_speedup"], 3.74)
          and close(perf["extended_vs_basic_same12"]["decode_speedup"], 5.87)
          and close(perf["extended_21item"]["e2e_median_ms"], 1457.7, 5e-3)
          and close(perf["basic_12item"]["e2e_median_ms"], 5054.6, 5e-3))
    sus = p14["sustained_thermal_final"]
    check("continuous_stop_6.96min", close(sus["continuous"]["wall_s"], 417.6) and close(sus["continuous"]["min"], 6.96)
          and "290/290" in sus["continuous"]["iterations"])
    check("paced_35min_27.8pct", close(sus["paced_35min"]["wall_min"], 35.005) and close(sus["paced_35min"]["duty_cycle_pct"], 27.8))
    check("short_context_s256_tokens_47_75", p14["short_context_qualification"]["S256"]["tokens_equal"].startswith("47/75")
          and p14["short_context_qualification"]["S256"]["eligible"] == 75)

    # Phase 5.17 final summary
    s17 = json.loads((ROOT / "results/measurements/phase5_17_summary.json").read_text())
    check("phase517_classifications", s17["classifications"] == {
        "numerical": "N2", "deterministic": "G2", "training": "T4", "context": "C3",
        "decoder": "D2", "thermal_sustained": "H1", "research": "Final B"})
    check("phase517_training_zero", s17["training"]["performed"] is False
          and s17["training"]["gpu_hours"] == 0.0 and s17["training"]["optimizer_steps"] == 0
          and s17["training"]["candidate_checkpoints"] == 0)
    check("wp3_g4_numbers", close(s17["wp3"]["G4_raw_MAE_reduction_pct"], 13.4, 5e-2)
          and close(s17["wp3"]["G4_recognition_delta_wer_pp"], -0.0604, 5e-5)
          and close(s17["wp3"]["G4_recognition_ci95"][0], -0.7857, 5e-5)
          and close(s17["wp3"]["G4_recognition_ci95"][1], 0.6386, 5e-5)
          and s17["wp3"]["promoted"] is False)
    check("wp4_mask_zero", s17["wp4"]["quantized_invalid_mass"] == 0.0
          and s17["wp4"]["desktop_probe_rows"] == 32640 and s17["wp4"]["physical_block0_fixtures"] == 71)
    check("wp6_tierB_regression", close(s17["wp6"]["tierB_delta_wer_pp"], 0.3281, 5e-5)
          and close(s17["wp6"]["tierB_delta_wer_ci95"][0], 0.0319, 5e-5)
          and close(s17["wp6"]["physical_delta_wer_pp"], -0.1907, 5e-5)
          and close(s17["wp6"]["physical_tokens_exact_pct"], 78.6765, 5e-3))
    check("wp7_s256_tokens_218_383", s17["wp7"]["eligible"] == 383 and s17["wp7"]["s256_capacity_rejected"] == 9
          and s17["wp7"]["tokens_exact"] == 218 and close(s17["wp7"]["tokens_exact_pct"], 56.9191, 5e-3))
    wp8 = s17["wp8"]
    check("wp8_primary_65.109", close(wp8["primary"]["wall_min"], 65.1087, 5e-4)
          and wp8["primary"]["jobs_ok"] == 457 and wp8["primary"]["jobs_scheduled"] == 457
          and close(wp8["primary"]["effective_offered_rate"], 0.970324, 5e-6)
          and close(wp8["primary"]["max_all_zone_temp_c"], 70.558, 5e-4)
          and close(wp8["primary"]["max_soc_temp_c"], 66.2, 5e-4)
          and wp8["primary"]["tokens_equal_baseline"] == "457/457")
    ex = wp8["exact1x"]
    add = json.loads((ROOT / "results/measurements/phase5_17_exact1x_addendum.json").read_text())
    check("wp8_exact1x_65.064_470_470", ex["status"] == "completed_clean" and ex["jobs_ok"] == 470
          and ex["jobs_scheduled"] == 470 and close(ex["wall_s"], 3903.839, 5e-3)
          and close(add["wall_min"], 65.064, 5e-3)
          and close(add["thermal_max_all_zone_c"], 77.57, 5e-4)
          and close(add["thermal_max_soc_c"], 70.9, 5e-4)
          and add["tokens_exact_baseline"] == 470 and add["baseline_n"] == 470
          and close(add["offered_audio_rate_processed"], 0.999498, 5e-6)
          and close(add["canonical_recognition"]["wer_pct"], 11.5234375, 5e-6)
          and close(add["canonical_recognition"]["cer_pct"], 3.616748558, 5e-6))

    # Phase 5.17 CSV tables present and consistent
    p517_tables = ROOT / "results/tables/phase5_17"
    for name in ("consolidated_phase517_metrics.csv", "matched450_corrected_comparisons.csv",
                 "wp6_expanded1200_desktop_basic_vs_extended.csv", "corrected_timing_table.csv",
                 "screening80_corrected_comparisons.csv"):
        check(f"table_present_{name}", (p517_tables / name).is_file() and len((p517_tables / name).read_text().splitlines()) > 1)
    cmp_rows = {r["comparison"]: r for r in csv.DictReader((p517_tables / "matched450_corrected_comparisons.csv").open())}
    bd = cmp_rows["physical_basic_vs_desktop_basic"]
    check("matched450_csv_corrected_p_not_old", close(bd["p_wer_randomization_10000"], 0.17088, 5e-5)
          and close(bd["old_invalid_ordinary_bootstrap_p_wer"], 0.506, 5e-6))
    wp6_rows = {r["scope"]: r for r in csv.DictReader((p517_tables / "wp6_expanded1200_desktop_basic_vs_extended.csv").open())}
    check("wp6_csv_tierB", close(wp6_rows["tierB_only_208"]["delta_wer_pp"], 0.328064, 5e-5)
          and close(wp6_rows["tierA_only_992"]["delta_wer_pp"], -0.075240, 5e-5))

    # Public evidence index & claim matrix
    idx_rows = list(csv.DictReader((ROOT / "results/measurements/PUBLIC_EVIDENCE_INDEX.csv").open()))
    check("public_index_rows", len(idx_rows) == 18)
    idx_txt = json.dumps(idx_rows)
    for needle in ("11.8465", "12.3851", "11.9546", "12.5315", "8.3227", "8.2648", "218/383", "470/470",
                   "6.96", "65.064", "77.570", "70.9"):
        check(f"index_mentions_{needle}", needle in idx_txt)
    claims = list(csv.DictReader((ROOT / "results/measurements/CLAIM_EVIDENCE_MATRIX.csv").open()))
    check("claims_71", len(claims) == 71 and claims[0]["claim_id"] == "C01" and claims[-1]["claim_id"] == "C71")
    by = {c["claim_id"]: c for c in claims}
    check("claim_C05_valid_p_no_current_old_p", "p=.756" in by["C05"]["uncertainty_or_test"]
          and "old ordinary-bootstrap p=.738/.774 are invalid" in by["C05"]["uncertainty_or_test"].lower())
    check("claim_C13_marked_historical", by["C13"]["status"].startswith("Historical Phase 5.12 only"))
    check("claim_matrix_synced_historical_v1_1_1", (ROOT / "results/measurements/CLAIM_EVIDENCE_MATRIX.csv").read_bytes()
          == (ROOT / "historical/preprint_v1_1_1/CLAIM_EVIDENCE_MATRIX.csv").read_bytes())
    db_lines = (ROOT / "results/measurements/phase5_17_experiment_database.jsonl").read_text().splitlines()
    check("experiment_database_161", len(db_lines) == 161)
    check("experiment_database_sanitized", all(("/ho" + "me/") not in l and ("is" + "butler") not in l for l in db_lines))
    for name in ("README.md", "historical/CURRENT_DECISIONS.md", "METHODOLOGY.md", "EXPERIMENTS.md",
                 "REPRODUCIBILITY.md", "LIMITATIONS.md", "historical/STATUS_TERMINOLOGY.md",
                 "historical/phases/PHASE_5_14_STATUS.md", "historical/phases/PHASE_5_17_STATUS.md", "docs/CHRONOLOGY.md",
                 "docs/HISTORICAL_IDS.md", "docs/EVIDENCE_INDEX.md", "docs/EVIDENCE_ERRATA.md"):
        check(f"doc_present_{name}", (ROOT / name).is_file() and (ROOT / name).stat().st_size > 200)
    check("phase514_status_banner", "historical" in (ROOT / "historical/phases/PHASE_5_14_STATUS.md").read_text()[:500].lower())
    check("phase517_status_banner", "historical" in (ROOT / "historical/phases/PHASE_5_17_STATUS.md").read_text()[:500].lower())

    failed = [c for c in checks if not c[1]]
    print(json.dumps({"checks": len(checks), "failed": len(failed),
                      "failures": [{"name": n, "detail": d} for n, ok, d in checks if not ok]}, indent=1))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
