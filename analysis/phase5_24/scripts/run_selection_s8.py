#!/usr/bin/env python3
"""Isolated human-labelled calibration baseline S8.

Reads previously persisted core calibration sample identities (selection_decisions_before_evaluation.npz)
and a separate human-reference-derived edit table. Computes corpus WER on each stored calibration
subset, ties lower CER, lower total (word+char) edits, lexicographic candidate id. Persists S8
selections in a separate file before recognition evaluation of selections. No other method reads
this label file.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]; OUTDIR=ROOT/'phase5_24/07_candidate_selection'
CIDS=['S0_bm02','S0_b00','S0_bp02','S0_bp04','S0_bp06','S0_bp08','S1_bm02','S1_b00','S1_bp02','S1_bp04','S1_bp06','S1_bp08']

def select_s8(wsum, csum, rwsum, rcsum):
    wer=np.array([wsum[i]/rwsum[i] if rwsum[i] else 0.0 for i in range(len(CIDS))])
    cer=np.array([csum[i]/rcsum[i] if rcsum[i] else 0.0 for i in range(len(CIDS))])
    tot=wsum+csum
    vmin=float(wer.min()); tol=1e-12*max(1.0,abs(vmin))
    cand=[i for i in range(len(CIDS)) if wer[i] <= vmin+tol]
    cmin=min(cer[i] for i in cand); tol2=1e-12*max(1.0,abs(cmin))
    cand=[i for i in cand if cer[i] <= cmin+tol2]
    emin=min(tot[i] for i in cand); tole=1e-12*max(1.0,abs(emin))
    cand=[i for i in cand if tot[i] <= emin+tole]
    return int(min(cand,key=lambda i:CIDS[i]))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--core',default=str(OUTDIR/'selection_decisions_before_evaluation.npz'))
    ap.add_argument('--labels-csv',default=str(OUTDIR/'labeled_calibration_edits_2048.csv'))
    ap.add_argument('--out',default=str(OUTDIR/'selection_s8_decisions_before_evaluation.npz'))
    a=ap.parse_args(); t0=time.time()
    z=np.load(a.core,allow_pickle=False)
    exp_ids=[str(x) for x in z['exp_ids']]; sample_offsets=z['sample_offsets']; sample_ids=z['sample_ids']
    n_draws=len(sample_offsets)-1
    rows={r['exp_id']:r for r in csv.DictReader(open(a.labels_csv,encoding='utf-8'))}
    # build arrays N x C: word_edits, char_edits, ref_words, ref_chars
    N=len(exp_ids); C=len(CIDS)
    wed=np.zeros((N,C)); ced=np.zeros((N,C)); rw=np.zeros((N,C)); rc=np.zeros((N,C))
    for i,eid in enumerate(exp_ids):
        r=rows[eid]
        for ci,c in enumerate(CIDS):
            wed[i,ci]=float(r[f'{c}_word_edits']); ced[i,ci]=float(r[f'{c}_char_edits'])
            rw[i,ci]=float(r[f'{c}_ref_words']); rc[i,ci]=float(r[f'{c}_ref_chars'])
    # verify references identical across candidates
    for ci in range(1,C):
        assert np.array_equal(rw[:,ci],rw[:,0]) and np.array_equal(rc[:,ci],rc[:,0])
    sel=np.zeros(n_draws,dtype=np.uint8)
    for di in range(n_draws):
        idx=sample_ids[sample_offsets[di]:sample_offsets[di+1]]
        sel[di]=select_s8(wed[idx].sum(axis=0),ced[idx].sum(axis=0),rw[idx].sum(axis=0),rc[idx].sum(axis=0))
    cfg={'schema':'phase5_24.selection_s8_decisions.v1','method':'S8','candidate_ids':CIDS,
         'core_config_hash':str(z['config_hash']),'core_file_sha256':hashlib.sha256(Path(a.core).read_bytes()).hexdigest(),
         'labels_file_sha256':hashlib.sha256(Path(a.labels_csv).read_bytes()).hexdigest(),
         'rule':'corpus WER on stored calibration subset; ties lower CER; ties lower total word+char edits; ties lexicographic candidate_id',
         'tie_tolerance':'1e-12*max(1,abs(value))',
         'selection_timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
         'persisted_before_evaluation':True}
    np.savez_compressed(a.out,selected_s8=sel,config_hash=np.array(hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()),
        core_config_hash=z['config_hash'],timestamp_utc=np.array(cfg['selection_timestamp_utc']))
    Path(a.out).with_suffix('.config.json').write_text(json.dumps(cfg,indent=1)+'\n')
    print(json.dumps({'done':True,'n_draws':int(n_draws),'wall_s':round(time.time()-t0,2),
                      'sample_selection_counts':{CIDS[int(k)]:int((sel==k).sum()) for k in np.unique(sel)}}))

if __name__=='__main__': main()
