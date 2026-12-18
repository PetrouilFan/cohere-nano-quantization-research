#!/usr/bin/env python3
"""Verify public-safe Phase 5.27 aggregates, privacy and key claims."""
from pathlib import Path
import csv, hashlib, json, sys

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT / 'results/phase5_27'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()


def main():
    # Checksums and manifest
    for line in (RES / 'SHA256SUMS').read_text().splitlines():
        if not line.strip():
            continue
        h, rel = line.split('  ', 1)
        p = RES / rel
        assert p.exists() and sha(p) == h, rel
    manifest = json.loads((RES / 'MANIFEST.json').read_text())
    for rel, meta in manifest['files'].items():
        p = RES / rel
        assert p.exists() and p.stat().st_size == meta['bytes'] and sha(p) == meta['sha256'], rel
    # Privacy scan
    bad_patterns = ['X00893', 'X01146', 'X01533', 'X03322', 'E-SPK-', '/' + 'home/',
                    'petrouil@', 'HF_TOKEN', 'GITHUB_TOKEN', 'SECRET']
    for p in RES.rglob('*'):
        if p.is_file() and p.suffix in {'.csv', '.json', '.md', '.txt'}:
            t = p.read_text(errors='ignore')
            for bad in bad_patterns:
                assert bad not in t, (p, bad)
    # Restored failure-excluded B128 table
    rows = {r['method']: r for r in csv.DictReader((RES / 'failure_excluded_selection_B128.csv').open())}
    assert list(rows) == ['S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8']
    expected = {'S0': 5.7449, 'S1': 5.6630, 'S2': 5.5529, 'S3': 5.5513,
                'S4': 5.5364, 'S5': 5.5567, 'S6': 5.5806, 'S7': 5.5814, 'S8': 5.6163}
    for m, v in expected.items():
        assert abs(float(rows[m]['wer_failure_excluded_pct']) - v) < 0.0002, (m, rows[m]['wer_failure_excluded_pct'])
    # S4 lowest point; no established superiority over reference-free methods
    assert min(rows, key=lambda m: float(rows[m]['wer_failure_excluded_pct'])) == 'S4'
    for m in ['S1', 'S2', 'S3', 'S5', 'S6', 'S7', 'S8']:
        lo = float(rows[m]['predictive_ci95_low_delta_vs_S4_pp'])
        hi = float(rows[m]['predictive_ci95_high_delta_vs_S4_pp'])
        assert lo <= 0 <= hi, (m, lo, hi)
    assert float(rows['S0']['predictive_ci95_low_delta_vs_S4_pp']) > 0
    assert abs(float(rows['S5']['point_delta_vs_S4_failure_excluded_pp']) - 0.0203) < 1e-4
    # all budgets table 126 rows
    ab = list(csv.DictReader((RES / 'failure_excluded_selection_all_budgets.csv').open()))
    assert len(ab) == 126 and {int(r['budget_recordings']) for r in ab} == {8, 16, 32, 64, 128, 256, 500}
    # pairwise 72 rows; only Frozen differs from S4 on failure-excluded predictive CIs
    pw = list(csv.DictReader((RES / 'method_pairwise_contrasts_B128.csv').open()))
    assert len(pw) == 72
    ex_vs_s4 = []
    for r in pw:
        if r['cohort'] == 'failure_excluded' and 'S4' in (r['method_a'], r['method_b']) and 'S0' not in (r['method_a'], r['method_b']):
            ex_vs_s4.append(r)
            assert r['predictive_excludes_zero'] == 'false', r
    assert len(ex_vs_s4) == 7
    # failure-aware selector summary
    fs = json.loads((RES / 'FAILURE_AWARE_SELECTION_SUMMARY.json').read_text())
    assert fs['status'].startswith('post hoc exploratory')
    for k in ['uses_human_transcripts', 'uses_wer', 'uses_reference_word_counts',
              'uses_evaluation_fold_failure_outcomes',
              'uses_recording_labels_outside_sampled_calibration_subset']:
        assert fs['information_boundaries'][k] is False, k
    assert fs['generation_limit_semantics']['hit_limit_equals_missing_eos'] is True
    assert fs['generation_limit_semantics']['events_combined_by_sum'] is False
    assert abs(fs['B128_delta_vs_S4_complete_pp'] - 0.002406) < 1e-5
    assert abs(fs['B128_delta_vs_S4_failure_excluded_pp'] - 0.002419) < 1e-5
    assert fs['campaign_cost']['estimated_total_desktop_metric_analysis_s_per_recording'] > 65.0
    assert fs['campaign_cost']['ratio_vs_encoder_only_S4'] > 27.0
    assert fs['replay_wall_s'] < 10.0
    f1rows = list(csv.DictReader((RES / 'failure_aware_budget_summary.csv').open()))
    assert len(f1rows) == 7
    assert abs(float(fs['B128_selected_wer_complete_pct']) - 5.9784) < 0.0002
    assert abs(float(fs['B128_selected_wer_failure_excluded_pct']) - 5.5388) < 0.0002
    b128 = next(r for r in f1rows if int(r['budget_recordings']) == 128)
    assert abs(float(b128['prob_calibration_draw_any_generation_limit_event']) - 0.1778) < 1e-9
    assert abs(float(b128['prob_decision_changed_vs_S4']) - 0.0592) < 1e-9
    assert abs(float(b128['prob_decision_selected_config_heldout_generation_limit_failure']) - 0.1956) < 1e-9
    assert int(b128['n_decisions_changed_vs_S4']) == 296
    for r in f1rows:
        assert float(r['delta_vs_S4_complete_pp']) >= 0
        assert float(r['delta_vs_S4_failure_excluded_pp']) >= 0
        assert float(r['predictive_ci95_delta_vs_S4_complete_low_pp']) <= 0 <= float(r['predictive_ci95_delta_vs_S4_complete_high_pp'])
        assert float(r['predictive_ci95_delta_vs_S4_failure_excluded_low_pp']) <= 0 <= float(r['predictive_ci95_delta_vs_S4_failure_excluded_high_pp'])
    exp = list(csv.DictReader((RES / 'calibration_event_exposure.csv').open()))
    assert len(exp) == 7
    assert abs(float(exp[0]['prob_draw_any_generation_limit_event']) - 0.0124) < 1e-9
    assert abs(float(exp[-1]['prob_draw_any_generation_limit_event']) - 0.5688) < 1e-9
    # Dataset decomposition
    dj = json.loads((RES / 'DATASET_DECOMPOSITION_SUMMARY.json').read_text())
    assert dj['complete_gap_word_edits'] == 123 and dj['failure_excluded_gap_word_edits'] == 5
    assert dj['voxforge_share_of_complete_gap_word_edits'] == 132
    assert dj['vf_a_contribution_word_edits'] == 113
    assert abs(dj['vf_a_fraction_of_complete_gap'] - 113 / 123) < 1e-5
    ds = {r['dataset']: r for r in csv.DictReader((RES / 'dataset_decomposition.csv').open())}
    assert ds['CommonVoice17 Greek']['lowest_observed_wer_candidate'] == 'S0_bp04'
    assert ds['LibriSpeech']['lowest_observed_wer_candidate'] == 'S0_bp06'
    assert ds['VoxForge Greek']['lowest_observed_wer_candidate'] == 'S1_bp06'
    assert len({r['lowest_observed_wer_candidate'] for r in ds.values()}) == 3
    # Safeguard
    sg = json.loads((RES / 'REPETITION_SAFEGUARD_SUMMARY.json').read_text())
    assert sg['outputs_evaluated']['outputs'] == 18156
    assert sg['total_triggers'] == 3 and sg['triggers_all_on_baseline_generation_limit'] == 3
    assert sg['triggers_on_baseline_normal_eos'] == 0
    assert 'not physically deployed' in sg['status'] and 'not prospectively validated' in sg['status']
    assert len(sg['triggered_known_cases']) == 3
    # Figures / manuscript exist
    for name, min_size in [('paper/preprint.pdf', 50000), ('paper/supplementary.pdf', 50000),
                           ('paper/main.tex', 1000), ('paper/supplementary.tex', 1000),
                           ('results/phase5_27/figure_data/figure3_cost_vs_selection.csv', 100)]:
        p = ROOT / name
        assert p.exists() and p.stat().st_size > min_size, name
    print('Phase 5.27 public evidence verification passed: restored failure-excluded ranking, F1 null result, 17.78% calibration event exposure, 5.92% decisions changed, dataset decomposition, safeguard and privacy.')


if __name__ == '__main__':
    sys.exit(main())
