"""Public tests for final Phase 5.26 aggregates, privacy and figure regeneration."""
from __future__ import annotations
import csv, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'analysis/phase5_26/scripts'

def test_public_phase5_26_verifier():
    p = subprocess.run([sys.executable, str(SCRIPTS / 'verify_public_evidence.py')], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr + p.stdout[:1000]

def test_phase5_26_tables_and_privacy():
    res = ROOT / 'results/phase5_26'
    dist = json.loads((res / 'DISTINGUISHABILITY_SUMMARY.json').read_text())
    assert dist['complete_cohort']['winner'] == 'S1_bp06'
    assert dist['pairwise_resolution_counts_complete']['holm_significant_0_05'] == 9
    assert dist['pairwise_resolution_counts_complete']['nominal_ci_excludes_zero'] == 20
    assert dist['pairwise_resolution_counts_failure_excluded']['holm_significant_0_05'] == 12
    fs = json.loads((res / 'FAILURE_SYNTHESIS.json').read_text())
    assert fs['generation_limit_frequency']['hit_limit_outputs'] == 5
    assert fs['gap_s0_bp06_minus_s1_bp06']['complete_word_edits_gap'] == 123
    assert fs['gap_s0_bp06_minus_s1_bp06']['failure_excluded_word_edits_gap'] == 5
    assert len(list(csv.DictReader((res / 'PAIRWISE_CONTRASTS_COMPLETE.csv').open()))) == 66
    assert len(list(csv.DictReader((res / 'PAIRWISE_CONTRASTS_FAILURE_EXCLUDED.csv').open()))) == 66
    for p in res.rglob('*'):
        if p.is_file() and p.suffix in {'.csv', '.json', '.md', '.txt'}:
            t = p.read_text(errors='ignore')
            for bad in ['X00893', 'X01146', 'X01533', 'X03322', 'E-SPK-']:
                assert bad not in t, (p, bad)

def test_phase5_26_figures_regenerate_from_public_data(tmp_path):
    out = tmp_path / 'figs'
    p = subprocess.run([sys.executable, str(SCRIPTS / 'regenerate_public_figures.py'), '--out-dir', str(out)], cwd=ROOT, capture_output=True, text=True, timeout=180)
    assert p.returncode == 0, p.stderr
    pdfs = sorted(out.glob('*.pdf'))
    assert len(pdfs) == 4 and all(x.stat().st_size > 2000 for x in pdfs), pdfs
