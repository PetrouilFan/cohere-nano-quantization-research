"""Public tests for final Phase 5.25 aggregates, privacy, oracle audit and figure regeneration."""
from __future__ import annotations
import csv, json, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/'analysis/phase5_25/scripts'
def test_public_phase5_25_verifier():
    p=subprocess.run([sys.executable,str(SCRIPTS/'verify_public_evidence.py')],cwd=ROOT,capture_output=True,text=True,timeout=120)
    assert p.returncode==0, p.stderr+p.stdout[:1000]
def test_phase5_25_tables_and_privacy():
    res=ROOT/'results/phase5_25'
    sp=list(csv.DictReader((res/'SOFTMAX_PAIRED_EFFECTS.csv').open()))
    assert len(sp)==12 and {r['cohort'] for r in sp}=={'full','failure_excluded'}
    assert all(float(r['M2_valid_mae_diff'])>0 for r in sp)
    rc=list(csv.DictReader((res/'MATCHED_RANK_CORRELATIONS.csv').open()))
    assert len(rc)==36
    full={r['metric_id']:r for r in rc if r['cohort']=='full'}
    matched={r['metric_id']:r for r in rc if r['cohort']=='matched_failure_excluded'}
    assert abs(float(full['M3']['spearman'])-0.315)<0.002 and abs(float(matched['M3']['spearman'])-0.846)<0.002
    oc=list(csv.DictReader((res/'ORACLE_COMPARISON.csv').open()))
    assert len(oc)==9 and all(r['fold_pred_excludes_zero']=='True' for r in oc)
    assert sum(r['global_pred_excludes_zero']=='True' for r in oc)==1
    for p in res.rglob('*'):
        if p.is_file() and p.suffix in {'.csv','.json','.md','.txt'}:
            t=p.read_text(errors='ignore')
            for bad in ['X00893','X01146','X01533','X03322','E-SPK-']:
                assert bad not in t, (p,bad)
def test_phase5_25_figures_regenerate_from_public_data(tmp_path):
    out=tmp_path/'figs'
    p=subprocess.run([sys.executable,str(SCRIPTS/'regenerate_public_figures.py'),'--out-dir',str(out)],cwd=ROOT,capture_output=True,text=True,timeout=180)
    assert p.returncode==0, p.stderr
    pdfs=sorted(out.glob('*.pdf'))
    assert len(pdfs)==8 and all(x.stat().st_size>2000 for x in pdfs), pdfs
    assert (ROOT/'paper/preprint.pdf').exists() and (ROOT/'paper/supplementary.pdf').exists()
