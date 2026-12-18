#!/usr/bin/env python3
"""Verify public-safe Phase 5.24 aggregate evidence, manifest, and privacy constraints."""
from __future__ import annotations
import csv, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT/'results/phase5_24'

def sha256(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''): h.update(chunk)
    return h.hexdigest()

def main():
    checks={}
    def ck(name,cond,detail=''):
        checks[name]={'ok':bool(cond),'detail':str(detail)}
        if not cond: raise AssertionError(f'{name}: {detail}')
    # manifest
    man=json.loads((RES/'MANIFEST.json').read_text())
    files=man['files']
    ck('manifest_count', len(files)>=20, len(files))
    bad=[]
    for rel,meta in files.items():
        p=RES/rel
        if not p.exists() or p.stat().st_size!=meta['bytes'] or sha256(p)!=meta['sha256']:
            bad.append(rel)
    ck('manifest_hashes_match', not bad, bad)
    # candidate grid / distinctness
    grid=list(csv.DictReader((RES/'CANDIDATE_GRID.csv').open()))
    ck('candidate_grid_12', len(grid)==12 and len({r['candidate_id'] for r in grid})==12, len(grid))
    dj=json.loads((RES/'CANDIDATE_EFFECTIVE_DISTINCTNESS.json').read_text())
    ck('distinct_no_duplicates', dj['effective_duplicate_pairs']==[] and dj['pair_count']==66 and dj['min_fraction_recordings_different']==1.0, dj)
    # recognition
    rec=list(csv.DictReader((RES/'CANDIDATE_RECOGNITION_RESULTS.csv').open()))
    ck('recognition_12', len(rec)==12, len(rec))
    by={r['candidate_id']:r for r in rec}
    ck('recognition_reference_words', all(int(r['reference_words'])==33048 and int(r['n'])==2048 for r in rec), '33048/2048')
    ck('recognition_best_fixed', by['S1_bp06']['candidate_id']=='S1_bp06' and abs(float(by['S1_bp06']['wer_pct'])-5.610021786)<1e-6, by['S1_bp06']['wer_pct'])
    ck('recognition_frozen', abs(float(by['S0_b00']['wer_pct'])-6.1335027838)<1e-6, by['S0_b00']['wer_pct'])
    ck('recognition_hit_limits', int(by['S0_b00']['hit_limit_count'])==1 and int(by['S0_bp04']['hit_limit_count'])==1 and int(by['S1_bp06']['hit_limit_count'])==0, 'hit limits')
    # numerical
    num=list(csv.DictReader((RES/'CANDIDATE_NUMERICAL_RESULTS.csv').open()))
    ck('numerical_12', len(num)==12, len(num))
    nby={r['candidate_id']:r for r in num}
    ck('numerical_m3_optimum', abs(float(nby['S0_bp06']['M3_valid_rel_l2_mean'])-0.3740)<1e-3, nby['S0_bp06']['M3_valid_rel_l2_mean'])
    ck('numerical_m5_finite', all(abs(float(r[k])-float(r[k]))<1e-6 for r in num for k in ['M5_channel_norm_mae_mean','M5_channel_norm_mae_ci_low','M5_channel_norm_mae_ci_high']), 'finite')
    # selection
    sel=list(csv.DictReader((RES/'SELECTION_RESULTS.csv').open()))
    ck('selection_rows_63', len(sel)==63, len(sel))
    ck('selection_methods_budgets', {r['method'] for r in sel}==set('S0 S1 S2 S3 S4 S5 S6 S7 S8'.split()) and {int(r['budget_recordings']) for r in sel}=={8,16,32,64,128,256,500}, '9x7')
    reg=json.loads((RES/'REGRET_ANALYSIS_PUBLIC.json').read_text())
    p=reg['primary_contrast_B128']
    ck('primary_s5_s4_point', abs(p['mean_delta_wer_pp']+0.1100641491)<1e-6, p['mean_delta_wer_pp'])
    ck('primary_s5_s4_ci', all(abs(a-b)<1e-5 for a,b in zip(p['delta_wer_mc_ci95'],[-0.8756256282,0.1764885947])), p['delta_wer_mc_ci95'])
    ck('selection_oracle', abs(reg['oracle']['per_fold_pooled_wer_pct']-5.4920116195)<1e-6 and reg['oracle']['global_fixed_candidate']=='S1_bp06', reg['oracle'])
    dur=list(csv.DictReader((RES/'SELECTION_DURATION_EXPLORATORY_RESULTS.csv').open()))
    ck('duration_rows_27', len(dur)==27, len(dur))
    costs=list(csv.DictReader((RES/'SELECTION_COSTS.csv').open()))
    cby={r['method']:r for r in costs}
    ck('cost_ratio', float(cby['S5']['measured_metric_analysis_wall_per_recording_s'])>60 and float(cby['S4']['measured_metric_analysis_wall_per_recording_s'])<3, 'M6 vs M3')
    # failure public sanitization
    ft=(RES/'FAILURE_INFLUENCE_PUBLIC.csv').read_text()
    ck('failure_no_opaque_ids', all(x not in ft for x in ['X00893','X01146','X03322','X01533']), 'opaque IDs removed')
    fig7=list(csv.DictReader((RES/'figure_data/figure7_failure_eos_trajectories.csv').open()))
    ck('figure7_no_opaque_id', 'opaque_id' not in fig7[0] and len(fig7)>500, len(fig7))
    # claims
    cl=list(csv.DictReader((RES/'CLAIM_EVIDENCE_MATRIX.csv').open()))
    ck('claim_matrix_11', len(cl)==11, len(cl))
    fs=json.loads((RES/'PRIMARY_FAILURE_SENSITIVITY_PUBLIC.json').read_text())
    ck('primary_failure_sensitivity', abs(fs['excluded_candidates']['cells']['S0_bp06']['wer_pct']-5.5357)<0.002 and abs(fs['excluded_candidates']['cells']['S1_bp06']['wer_pct']-5.5205)<0.002 and abs(fs['excluded_selection_B128']['methods']['S4']['mean_wer_pct']-5.5364)<0.002, 'failure sensitivity values')
    ck('failure_sensitivity_no_ids', all(x not in (RES/'PRIMARY_FAILURE_SENSITIVITY_PUBLIC.json').read_text() for x in ['X00893','X01146','X01533']), 'IDs removed')
    ck('claim_matrix_matches_paper', (RES/'CLAIM_EVIDENCE_MATRIX.csv').read_bytes()==(ROOT/'paper/CLAIM_EVIDENCE_MATRIX.csv').read_bytes(), 'byte-equal')
    # paper pdfs exist
    for name in ['paper/preprint.pdf','paper/technical_report.pdf','paper/supplementary.pdf']:
        ck('exists_'+name.replace('/','_'), (ROOT/name).exists() and (ROOT/name).stat().st_size>50000, (ROOT/name).stat().st_size if (ROOT/name).exists() else 0)
    # public private-data column guard
    for fname,cols in [('CANDIDATE_RECOGNITION_RESULTS.csv',{'exp_id','transcript','tokens','speaker_cluster'}),
                       ('CANDIDATE_NUMERICAL_RESULTS.csv',{'exp_id','transcript','tokens'}),
                       ('SELECTION_RESULTS.csv',{'exp_id','transcript'}),
                       ('SELECTION_STABILITY.csv',{'exp_id','transcript'})]:
        hdr=set(next(csv.reader((RES/fname).open())))
        ck('no_private_cols_'+fname, not (hdr & cols), sorted(hdr & cols))
    out={'ok':all(v['ok'] for v in checks.values()),'n_checks':len(checks),'checks':checks}
    print(json.dumps(out,indent=1)[:4000])
    return 0 if out['ok'] else 1

if __name__=='__main__':
    sys.exit(main())
