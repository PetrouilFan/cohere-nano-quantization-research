"""Public tests for Phase 5.27 corrected release, failure-aware selector and privacy."""
from __future__ import annotations
import csv, importlib.util, json, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'analysis/phase5_27/scripts'


def _load_selector():
    spec = importlib.util.spec_from_file_location('failure_aware_selection', SCRIPTS / 'failure_aware_selection.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_public_phase5_27_verifier():
    p = subprocess.run([sys.executable, str(SCRIPTS / 'verify_public_evidence.py')], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr + p.stdout[:1000]


def test_failure_aware_selector_rule_and_ties():
    s = _load_selector()
    cids = ['S0_bm02', 'S0_b00', 'S0_bp02', 'S0_bp04', 'S0_bp06']
    # Fewer observed generation-limit events overrides a lower fidelity metric.
    metrics = [0.10, 0.20, 0.30, 0.40, 0.50]
    counts = [2, 1, 0, 0, 0]
    assert s.select_failure_aware(counts, metrics, cids) == 2
    # Among zero-event candidates, lowest hidden relative-L2 wins.
    counts = [0, 0, 0, 0, 0]
    metrics = [0.50, 0.30, 0.20, 0.10, 0.40]
    assert s.select_failure_aware(counts, metrics, cids) == 3
    # Equal minimum metric within frozen tolerance breaks lexicographically, not by array order.
    reordered = ['S0_bp04', 'S0_bp02', 'S0_bp06']
    assert s.select_failure_aware([0, 0, 0], [0.3740, 0.3740, 0.3740], reordered) == 1
    assert s.argmin_lexicographic([0.2, 0.2], ['S1_bp06', 'S0_bp06']) == 1
    # One extra failure count on the numerical optimum changes decision only when observed.
    counts = [0, 0, 0, 0, 1]
    assert s.select_failure_aware(counts, [0.5, 0.4, 0.3, 0.2, 0.1], cids) == 3
    # Invalid inputs are rejected.
    for bad_counts, bad_metrics in [([-1, 0, 1, 0, 0], metrics), ([0.5, 0, 0, 0, 0], metrics),
                                    ([0, 0, 0, 0, 0], [float('nan'), 0, 0, 0, 0])]:
        try:
            s.select_failure_aware(bad_counts, bad_metrics, cids)
            raise AssertionError('invalid input accepted')
        except ValueError:
            pass


def test_failure_aware_selector_has_no_outcome_or_transcript_access():
    src = (SCRIPTS / 'failure_aware_selection.py').read_text()
    for token in ['open(', 'evaluation_outcomes', 'labeled_calibration', 'recognition_2048',
                  'exp_id', 'speaker_cluster', 'word_edits', 'ref_words']:
        assert token not in src, token


def test_phase5_27_restored_and_f1_tables():
    res = ROOT / 'results/phase5_27'
    rows = {r['method']: r for r in csv.DictReader((res / 'failure_excluded_selection_B128.csv').open())}
    assert abs(float(rows['S4']['wer_failure_excluded_pct']) - 5.5364) < 0.0002
    assert abs(float(rows['S5']['wer_failure_excluded_pct']) - 5.5567) < 0.0002
    assert abs(float(rows['S5']['point_delta_vs_S4_failure_excluded_pp']) - 0.0203) < 1e-4
    assert rows['S4']['rank_failure_excluded'] == '1'
    fs = json.loads((res / 'FAILURE_AWARE_SELECTION_SUMMARY.json').read_text())
    assert fs['information_boundaries']['uses_human_transcripts'] is False
    assert fs['information_boundaries']['uses_evaluation_fold_failure_outcomes'] is False
    assert abs(fs['B128_delta_vs_S4_complete_pp'] - 0.0024) < 0.0001
    b128 = next(r for r in csv.DictReader((res / 'failure_aware_budget_summary.csv').open())
                if r['budget_recordings'] == '128')
    assert abs(float(b128['prob_calibration_draw_any_generation_limit_event']) - 0.1778) < 1e-9
    assert abs(float(b128['prob_decision_changed_vs_S4']) - 0.0592) < 1e-9
    assert abs(float(b128['prob_decision_selected_config_heldout_generation_limit_failure']) - 0.1956) < 1e-9
    for r in csv.DictReader((res / 'failure_aware_budget_summary.csv').open()):
        assert float(r['delta_vs_S4_complete_pp']) >= 0
    dj = json.loads((res / 'DATASET_DECOMPOSITION_SUMMARY.json').read_text())
    assert dj['complete_gap_word_edits'] == 123 and dj['voxforge_share_of_complete_gap_word_edits'] == 132
    assert dj['vf_a_contribution_word_edits'] == 113
    sg = json.loads((res / 'REPETITION_SAFEGUARD_SUMMARY.json').read_text())
    assert sg['total_triggers'] == 3 and sg['triggers_all_on_baseline_generation_limit'] == 3
    assert sg['triggers_on_baseline_normal_eos'] == 0
    for p in res.rglob('*'):
        if p.is_file() and p.suffix in {'.csv', '.json', '.md', '.txt'}:
            t = p.read_text(errors='ignore')
            for bad in ['X00893', 'X01146', 'X01533', 'X03322', 'E-SPK-']:
                assert bad not in t, (p, bad)


def test_phase5_27_public_figure_regeneration(tmp_path):
    out = tmp_path / 'figs'
    p = subprocess.run([sys.executable, str(SCRIPTS / 'regenerate_public_figure.py'), '--out-dir', str(out)],
                       cwd=ROOT, capture_output=True, text=True, timeout=180)
    assert p.returncode == 0, p.stderr
    assert all((out / f'figure3_selection_cost_budget.{ext}').stat().st_size > 2000 for ext in ['pdf', 'png', 'svg'])
