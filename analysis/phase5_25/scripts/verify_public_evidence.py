#!/usr/bin/env python3
"""Verify public-safe Phase 5.25 aggregate evidence, manifest and privacy."""
from __future__ import annotations
import csv, hashlib, json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
RES=ROOT/'results/phase5_25'
def sha256(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for ch in iter(lambda:f.read(1<<20),b''): h.update(ch)
    return h.hexdigest()
def main():
    checks={}
    def ck(name,cond,detail=''):
        checks[name]={'ok':bool(cond),'detail':str(detail)}
        if not cond: raise AssertionError(f'{name}: {detail}')
    man=json.loads((RES/'MANIFEST.json').read_text())
    files=man['files']
    ck('manifest_count',len(files)>=28,len(files))
    bad=[]
    for rel,meta in files.items():
        p=RES/rel
        if not p.exists() or p.stat().st_size!=meta['bytes'] or sha256(p)!=meta['sha256']: bad.append(rel)
    ck('manifest_hashes_match',not bad,bad)
    HOME_PATH='/'+'home/'; MNT_PATH='/'+'mnt/'
    for rel in files:
        txt=(RES/rel).read_text(encoding='utf-8',errors='ignore')
        ck('no_private_ids_'+rel.replace('/','_'),all(x not in txt for x in ['X00893','X01146','X01533','X03322','E-SPK-' ,HOME_PATH,MNT_PATH]), 'clean')
    sp=list(csv.DictReader((RES/'SOFTMAX_PAIRED_EFFECTS.csv').open()))
    ck('softmax_rows_12',len(sp)==12 and {r['cohort'] for r in sp}=={'full','failure_excluded'},len(sp))
    full={r['bias_delta']:r for r in sp if r['cohort']=='full'}
    ck('softmax_valid_mae_sign',all(float(r['M2_valid_mae_diff'])>0 for r in sp),'all levels positive')
    ck('softmax_external_value',abs(float(full['0.06']['M2_valid_mae_diff'])-0.1358)<0.002 and abs(float(full['0.06']['wer_diff_pp'])+0.3722)<0.002,full['0.06'])
    sm=json.loads((RES/'SOFTMAX_MAIN_EFFECT_PUBLIC.json').read_text())
    ck('softmax_main_effect',abs(sm['main_effect_full']['wer_diff_pp']['mean']+0.25418)<0.001 and abs(sm['main_effect_full']['M2_valid_mae_diff']['mean']-0.12145)<0.001 and abs(sm['main_effect_failure_excluded']['wer_diff_pp']['mean']+0.03688)<0.001,'averages')
    rc=list(csv.DictReader((RES/'MATCHED_RANK_CORRELATIONS.csv').open()))
    ck('rank_rows_36',len(rc)==36,len(rc))
    fullm={r['metric_id']:r for r in rc if r['cohort']=='full'}
    matm={r['metric_id']:r for r in rc if r['cohort']=='matched_failure_excluded'}
    ck('rank_external_points',abs(float(fullm['M3']['spearman'])-0.315)<0.002 and abs(float(fullm['M12']['spearman'])-0.545)<0.002 and abs(float(matm['M3']['spearman'])-0.846)<0.002 and abs(float(matm['M12']['spearman'])-0.685)<0.002,'values')
    rb=json.loads((RES/'RANKING_BOOTSTRAP_RESULTS_PUBLIC.json').read_text())
    ck('rank_bootstrap_delta_ci',all(rb['metrics'][f'M{i}']['delta_matched_minus_full_spearman']['ci95'][0]<0<rb['metrics'][f'M{i}']['delta_matched_minus_full_spearman']['ci95'][1] for i in range(1,13)),'all include zero')
    inf=list(csv.DictReader((RES/'RANKING_INFLUENCE_PUBLIC.csv').open()))
    ck('influence_no_cluster_rows',all(r['scenario_type']!='single_speaker_cluster' for r in inf),len(inf))
    oc={r['method']:r for r in csv.DictReader((RES/'ORACLE_COMPARISON.csv').open())}
    ck('oracle_values',abs(float(oc['S0']['per_fold_oracle_observed_wer_pct'])-5.4920116)<1e-5 and abs(float(oc['S0']['global_fixed_oracle_observed_wer_pct'])-5.6100218)<1e-5, 'oracles')
    ck('oracle_fold_excludes_zero_all',all(oc[m]['fold_pred_excludes_zero']=='True' for m in ['S0','S1','S2','S3','S4','S5','S6','S7','S8']),'fold')
    ck('oracle_global_fold_only_frozen',all(oc[m]['global_pred_excludes_zero']==('True' if m=='S0' else 'False') for m in ['S0','S1','S2','S3','S4','S5','S6','S7','S8']),'global')
    cer={r['candidate_id']:r for r in csv.DictReader((RES/'CER_AUDIT.csv').open())}
    ck('cer_audit',abs(float(cer['S0_bp02']['cer_pct'])-1.759495)<0.001 and abs(float(cer['S1_bp06']['cer_pct'])-1.760050)<0.001,'cer')
    f7=list(csv.DictReader((RES/'figure_data/figure7_failure_eos_trajectories.csv').open()))
    ck('figure7_no_private_id',len(f7)>500 and 'opaque_id' not in f7[0],len(f7))
    for name in ['paper/preprint.pdf','paper/supplementary.pdf','paper/technical_report.pdf']:
        ck('exists_'+name.replace('/','_'),(ROOT/name).exists() and (ROOT/name).stat().st_size>50000,(ROOT/name).stat().st_size if (ROOT/name).exists() else 0)
    # privacy scan of new public-safe docs/files (exclude paper and historical where hardware names are allowed)
    pat=re.compile(r'('+re.escape('/')+r'home/|'+re.escape('/')+r'mnt/|[A-Za-z]:\\\\|100\.113\.\d+\.\d+|\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b|hf_[A-Za-z0-9]{10,}|api[_-]?key|password\s*=)',re.I)
    badp=[]
    for p in list((ROOT/'results/phase5_25').rglob('*'))+list((ROOT/'analysis/phase5_25').rglob('*')):
        if p.is_file() and p.suffix in {'.csv','.json','.md','.py','.txt'}:
            m=pat.search(p.read_text(errors='ignore'))
            if m: badp.append((str(p.relative_to(ROOT)),m.group(0)))
    ck('privacy_scan_new_public',not badp,badp)
    out={'ok':all(v['ok'] for v in checks.values()),'n_checks':len(checks),'checks':checks}
    print(json.dumps(out,indent=1)[:4000])
    return 0 if out['ok'] else 1
if __name__=='__main__': sys.exit(main())
