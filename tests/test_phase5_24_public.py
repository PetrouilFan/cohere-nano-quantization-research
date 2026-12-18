"""Public tests for Phase 5.24 aggregates, privacy, and selection/label separation."""
from __future__ import annotations
import csv, importlib.util, json, subprocess, sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/'analysis/phase5_24/scripts'

def _load(name):
    spec=importlib.util.spec_from_file_location(name, SCRIPTS/f'{name}.py')
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def test_public_phase5_24_verifier():
    proc=subprocess.run([sys.executable,str(SCRIPTS/'verify_public_evidence.py')],cwd=ROOT,capture_output=True,text=True,timeout=120)
    assert proc.returncode==0, proc.stderr+proc.stdout[:1000]

def test_public_tables_schema_and_values():
    res=ROOT/'results/phase5_24'
    grid=list(csv.DictReader((res/'CANDIDATE_GRID.csv').open()))
    assert len(grid)==12 and len({r['candidate_id'] for r in grid})==12
    rec=list(csv.DictReader((res/'CANDIDATE_RECOGNITION_RESULTS.csv').open()))
    assert len(rec)==12 and all(int(r['n'])==2048 and int(r['reference_words'])==33048 for r in rec)
    sel=list(csv.DictReader((res/'SELECTION_RESULTS.csv').open()))
    assert len(sel)==63 and {r['budget_recordings'] for r in sel}=={'8','16','32','64','128','256','500'}
    fs=json.loads((res/'PRIMARY_FAILURE_SENSITIVITY_PUBLIC.json').read_text())
    assert abs(fs['excluded_candidates']['cells']['S0_bp06']['wer_pct']-5.5357)<0.002
    assert abs(fs['excluded_selection_B128']['methods']['S4']['mean_wer_pct']-5.5364)<0.002
    assert all(x not in (res/'PRIMARY_FAILURE_SENSITIVITY_PUBLIC.json').read_text() for x in ['X00893','X01146','X01533'])
    # public figure data must not carry recording-linked token traces or opaque IDs
    f7=list(csv.DictReader((res/'figure_data/figure7_failure_eos_trajectories.csv').open()))
    assert len(f7)>500 and 'opaque_id' not in f7[0] and 'tokens' not in f7[0]
    assert {r['case_label'] for r in f7}=={'VF-A','VF-B','LS-A'}

def test_selection_core_schema_and_sampling_isolation():
    SC=_load('selection_core')
    import tempfile
    tmp=Path(tempfile.mkdtemp(prefix='p524_public_'))
    ids=['X00001','X00002']; cols=['exp_id']+[f'{c}__{m}' for c in SC.CIDS for m in SC.METRICS]
    # forbidden reference/outcome columns rejected
    for extra in ['S0_b00__reference_text','S0_b00__wer_pct']:
        p=tmp/(extra+'.csv')
        with p.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=cols+[extra]); w.writeheader()
            for eid in ids: w.writerow({'exp_id':eid,**{k:'0.0' for k in cols if k!='exp_id'},extra:'SECRET'})
        meta=tmp/'meta.csv'
        with meta.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=['exp_id','dataset','language','speaker_cluster','duration_s','fold']); w.writeheader()
            for i,eid in enumerate(ids): w.writerow({'exp_id':eid,'dataset':'D','language':'el','speaker_cluster':f'S{i}','duration_s':'1.0','fold':i})
        try:
            SC.load_inputs(p,meta)
            raise AssertionError('schema whitelist failed to reject '+extra)
        except Exception as e:
            assert 'unexpected metric-table columns' in str(e)
    # sampling deterministic/without replacement/dataset-stratified
    ds=np.array(['A','B']*25,dtype=object); pool=np.arange(50)
    s1=SC.sample_calibration_ids(pool,ds,['A','B'],10,1,0); s2=SC.sample_calibration_ids(pool,ds,['A','B'],10,1,0)
    assert np.array_equal(s1,s2) and len(set(s1.tolist()))==10
    assert int((ds[s1]=='A').sum())==5 and int((ds[s1]=='B').sum())==5

def test_core_selector_source_never_reads_human_references_or_outcomes():
    src=(SCRIPTS/'selection_core.py').read_text()
    for token in ['EXPANDED_MANIFEST_PRIVATE','evaluation_outcomes','labeled_calibration_edits','EXPANDED_RECOGNITION_RESULTS','per_recording_expanded','EXPANDED_MANIFEST_OPAQUE','PRIVATE_REFERENCE','ref_words']:
        assert token not in src, token
    assert 'load_inputs' in src and 'unexpected metric-table columns' in src
    assert 'labeled_calibration_edits' in (SCRIPTS/'run_selection_s8.py').read_text()
