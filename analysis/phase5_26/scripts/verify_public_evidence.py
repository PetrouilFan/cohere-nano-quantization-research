#!/usr/bin/env python3
"""Verify public-safe Phase 5.26 aggregate evidence and privacy constraints."""
from pathlib import Path
import csv, json, hashlib, sys

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT / 'results' / 'phase5_26'

def sha(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for ch in iter(lambda:f.read(1<<20), b''): h.update(ch)
    return h.hexdigest()

# checksums
sums = {}
for line in (RES / 'SHA256SUMS').read_text().splitlines():
    if not line.strip(): continue
    h, rel = line.split('  ', 1)
    sums[rel] = h
for rel, h in sums.items():
    p = RES / rel
    assert p.exists(), f'missing {rel}'
    assert sha(p) == h, f'checksum mismatch {rel}'
manifest = json.loads((RES / 'MANIFEST.json').read_text())
for rel, meta in manifest['files'].items():
    p = RES / rel
    assert p.exists() and p.stat().st_size == meta['bytes'] and sha(p) == meta['sha256'], rel

# privacy patterns
bad_patterns = ['X00893','X01146','X01533','X03322','E-SPK-','/'+'home/','petrouil@','HF_TOKEN','GITHUB_TOKEN']
for p in RES.rglob('*'):
    if p.is_file() and p.suffix in {'.csv','.json','.md','.txt'}:
        t = p.read_text(errors='ignore')
        for bad in bad_patterns:
            assert bad not in t, (p, bad)

dist = json.loads((RES / 'DISTINGUISHABILITY_SUMMARY.json').read_text())
full = dist['complete_cohort']; ex = dist['failure_excluded_cohort']
assert full['n_recordings'] == 2048 and full['n_clusters'] == 99 and full['reference_words'] == 33048
assert full['winner'] == 'S1_bp06' and abs(full['wer_pct']['S1_bp06'] - 5.6100) < 5e-4
assert abs(full['wer_pct']['S0_b00'] - 6.1335) < 5e-4
assert dist['pairwise_resolution_counts_complete'] == {'total_pairs':66,'nominal_ci_excludes_zero':20,'holm_significant_0_05':9,'bh_significant_0_05':15}
assert dist['pairwise_resolution_counts_failure_excluded']['holm_significant_0_05'] == 12
assert abs(full['winner_bootstrap_frequency']['S1_bp06'] - 0.5054) < 1e-9
assert ex['n_recordings'] == 2045 and ex['reference_words'] == 32986
assert abs(ex['wer_pct']['S1_bp06'] - 5.5205) < 5e-4
assert len(dist['best_relative_summary_complete']['holm11_indistinguishable_set']) == 9
assert dist['dataset_balanced']['best_candidate'] == 'S1_bp06'
assert abs(dist['dataset_balanced']['wer_pct']['S1_bp06'] - 9.6561) < 5e-4
rows = list(csv.DictReader((RES / 'PAIRWISE_CONTRASTS_COMPLETE.csv').open()))
assert len(rows) == 66 and sum(r['holm_significant_0_05'] == 'True' for r in rows) == 9
rows = list(csv.DictReader((RES / 'PAIRWISE_CONTRASTS_FAILURE_EXCLUDED.csv').open()))
assert len(rows) == 66 and sum(r['holm_significant_0_05'] == 'True' for r in rows) == 12
fs = json.loads((RES / 'FAILURE_SYNTHESIS.json').read_text())
assert fs['generation_limit_frequency']['hit_limit_outputs'] == 5
assert fs['generation_limit_frequency']['candidate_outputs_total'] == 24576
assert fs['generation_limit_frequency']['recordings_with_any_hit_limit'] == 3
assert fs['gap_s0_bp06_minus_s1_bp06']['complete_word_edits_gap'] == 123
assert fs['gap_s0_bp06_minus_s1_bp06']['failure_excluded_word_edits_gap'] == 5
assert fs['gap_s0_bp06_minus_s1_bp06']['vf_a_contribution'] == 113
assert fs['deterministic_replay']['headline']['all_12_cells_matched_stored_tokens_and_flags'] is True
cb = list(csv.DictReader((RES / 'CALIBRATION_BUDGET_SUMMARY.csv').open()))
s8_128 = next(r for r in cb if r['method']=='S8' and int(r['budget_recordings'])==128)
assert abs(float(s8_128['prob_within_0_25pp_of_empirical_best']) - 0.6556) < 1e-9
sel = list(csv.DictReader((ROOT/'results/phase5_24/SELECTION_RESULTS.csv').open()))
s5 = next(r for r in sel if r['method']=='S5' and int(r['budget_recordings'])==128)
s4 = next(r for r in sel if r['method']=='S4' and int(r['budget_recordings'])==128)
assert abs((float(s5['mean_wer_pct'])-float(s4['mean_wer_pct'])) - (-0.1101)) < 5e-4
sim = list(csv.DictReader((RES / 'SELECTION_POWER_SIMULATION.csv').open()))
assert len(sim) == 3*3*7*5
print('Phase 5.26 public evidence verification passed: 66 paired contrasts x2, 5/24,576 failures, 123->5 edit gap, privacy, checksums.')
