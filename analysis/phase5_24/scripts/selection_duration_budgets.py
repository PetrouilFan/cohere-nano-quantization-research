#!/usr/bin/env python3
"""Exploratory secondary duration-controlled selection budgets (60, 180, 600 s of calibration audio).

Implements the frozen protocol's secondary exploratory duration budgets analogously to the
recording-count core: within each calibration pool (speaker clusters disjoint from evaluation fold),
dataset-proportional duration targets are allocated (largest-remainder on seconds; here targets are
floating seconds proportional to pool audio duration), and recordings are sampled without
replacement in random order within each dataset until the target duration is reached. Sampling is
deterministic with SeedSequence([52400,800000,T,r,k]); S1 uses the same per-(r,k) seed as the core.
Persists unlabelled decisions (S0-S7) and separate S8 labelled decisions before evaluation join.
No metric/selection code reads human labels except the isolated S8 branch.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, time
from pathlib import Path
import numpy as np
import selection_core as SC

ROOT=Path(__file__).resolve().parents[3]; SEL=ROOT/'phase5_24/07_candidate_selection'
CIDS=SC.CIDS; METRICS=SC.METRICS; LEX_CIDS=SC.LEX_CIDS
DUR_BUDGETS=[60,180,600]
METHOD_METRIC=SC.METHOD_METRIC
SEED_DUR=800000

def select_s8(wsum, csum, rwsum, rcsum):
    wer=np.array([wsum[i]/rwsum[i] if rwsum[i] else 0.0 for i in range(len(CIDS))])
    cer=np.array([csum[i]/rcsum[i] if rcsum[i] else 0.0 for i in range(len(CIDS))])
    tot=wsum+csum
    vmin=float(wer.min()); tol=1e-12*max(1.0,abs(vmin))
    cand=[i for i in range(len(CIDS)) if wer[i]<=vmin+tol]
    cmin=min(cer[i] for i in cand); tol2=1e-12*max(1.0,abs(cmin))
    cand=[i for i in cand if cer[i]<=cmin+tol2]
    emin=min(tot[i] for i in cand); tole=1e-12*max(1.0,abs(emin))
    cand=[i for i in cand if tot[i]<=emin+tole]
    return int(min(cand,key=lambda i:CIDS[i]))

def sample_duration_ids(pool_indices, ds, dur, datasets, T, r, k):
    rng=np.random.default_rng(np.random.SeedSequence([SC.SEED_BASE,SEED_DUR,T,r,k]))
    durs={d: float(dur[pool_indices[ds[pool_indices]==d]].sum()) for d in datasets}
    total=sum(durs.values())
    chosen=[]
    for d in datasets:
        target=float(T)*durs[d]/total if total>0 else 0.0
        idx=np.sort(pool_indices[ds[pool_indices]==d])
        perm=rng.permutation(idx)
        take=[]; cum=0.0
        for ii in perm:
            if take and cum>=target: break
            take.append(int(ii)); cum += float(dur[ii])
            if cum>=target and take: break
        chosen.extend(take)
    chosen=np.array(sorted(chosen),dtype=np.int32)
    assert len(set(chosen.tolist()))==len(chosen)
    return chosen

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--metrics-csv',default=str(SEL/'selection_metrics_2048.csv'))
    ap.add_argument('--metadata-csv',default=str(SEL/'selection_metadata_2048.csv'))
    ap.add_argument('--labels-csv',default=str(SEL/'labeled_calibration_edits_2048.csv'))
    ap.add_argument('--outdir',default=str(SEL/'duration_exploratory'))
    ap.add_argument('--replicates',type=int,default=1000)
    ap.add_argument('--budgets',default=','.join(map(str,DUR_BUDGETS)))
    a=ap.parse_args(); t0=time.time(); outdir=Path(a.outdir); outdir.mkdir(parents=True,exist_ok=True)
    budgets=[int(x) for x in a.budgets.split(',')]; reps=a.replicates
    exp_ids,M,datasets,ds,dur,folds,clusters=SC.load_inputs(a.metrics_csv,a.metadata_csv)
    N=len(exp_ids); C=len(CIDS)
    cluster_fold={}
    for f,cl in zip(folds,clusters):
        if cl in cluster_fold: assert cluster_fold[cl]==f
        cluster_fold[cl]=f
    fold_ids=sorted(set(folds.tolist())); assert fold_ids==[0,1,2,3,4]
    # labels isolated array
    rows={r['exp_id']:r for r in csv.DictReader(open(a.labels_csv,encoding='utf-8'))}
    wed=np.zeros((N,C)); ced=np.zeros((N,C)); rw=np.zeros((N,C)); rc=np.zeros((N,C))
    for i,eid in enumerate(exp_ids):
        r=rows[eid]
        for ci,c in enumerate(CIDS):
            wed[i,ci]=float(r[f'{c}_word_edits']); ced[i,ci]=float(r[f'{c}_char_edits'])
            rw[i,ci]=float(r[f'{c}_ref_words']); rc[i,ci]=float(r[f'{c}_ref_chars'])
    for ci in range(1,C):
        assert np.array_equal(rw[:,ci],rw[:,0]) and np.array_equal(rc[:,ci],rc[:,0])
    n_draws=reps*len(fold_ids)*len(budgets)
    sample_offsets=np.zeros(n_draws+1,dtype=np.int64)
    sample_ids_list=[]; sample_durations=np.zeros(n_draws,dtype=np.float64)
    draw_reps=np.zeros(n_draws,dtype=np.int16); draw_folds=np.zeros(n_draws,dtype=np.int8); draw_budgets=np.zeros(n_draws,dtype=np.int16)
    metric_means=np.zeros((n_draws,C,len(METRICS)),dtype=np.float32)
    selected=np.zeros((n_draws,8),dtype=np.uint8); selected_s8=np.zeros(n_draws,dtype=np.uint8)
    frozen_idx=CIDS.index('S0_b00'); s1_cache={}; di=0
    for T in budgets:
        for k in fold_ids:
            pool=np.where(folds!=k)[0]
            for r in range(1,reps+1):
                chosen=sample_duration_ids(pool,ds,dur,datasets,T,r,k)
                sample_ids_list.append(chosen.astype(np.int32))
                sample_offsets[di+1]=sample_offsets[di]+len(chosen)
                sample_durations[di]=float(dur[chosen].sum())
                draw_reps[di]=r; draw_folds[di]=k; draw_budgets[di]=T
                vals=M[chosen].mean(axis=0); metric_means[di]=vals.astype(np.float32)
                selected[di,0]=frozen_idx
                key=(r,k)
                if key not in s1_cache:
                    rng1=np.random.default_rng(np.random.SeedSequence([SC.SEED_BASE,500000,r,k]))
                    s1_cache[key]=int(rng1.integers(0,C))
                selected[di,1]=s1_cache[key]
                for mi_out,meth in enumerate(['S2','S3','S4','S5','S6','S7']):
                    mi=METRICS.index(METHOD_METRIC[meth]); selected[di,2+mi_out]=SC.argmin_tiebreak(vals[:,mi],CIDS)
                selected_s8[di]=select_s8(wed[chosen].sum(axis=0),ced[chosen].sum(axis=0),rw[chosen].sum(axis=0),rc[chosen].sum(axis=0))
                di+=1
    sample_ids=np.concatenate(sample_ids_list)
    cfg={'schema':'phase5_24.selection_duration_exploratory_decisions.v1','methods_core':['S0','S1','S2','S3','S4','S5','S6','S7'],
         'metrics':METRICS,'candidate_ids':CIDS,'budgets_seconds':budgets,'replicates':reps,'seed_base':SC.SEED_BASE,
         'seed_scheme':'duration sampling RNG=SeedSequence([52400,800000,T,r,k]); S1 RNG=SeedSequence([52400,500000,r,k]) shared with core',
         'sampling':'dataset-proportional duration targets (T*pool_duration_d/pool_duration); random-order recordings without replacement within sorted dataset IDs until target reached; sample count varies',
         'exploratory':True,
         'metric_table_sha256':SC.sha_file(a.metrics_csv),'metadata_table_sha256':SC.sha_file(a.metadata_csv),
         'labels_file_sha256':SC.sha_file(a.labels_csv),
         'leakage_isolation':'core reads only unlabelled metric columns and opaque metadata/fold/duration; S8 in separate branch reading labels CSV',
         'persisted_before_evaluation':True,
         'selection_timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
    config_hash=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()
    out=outdir/'selection_duration_decisions_before_evaluation.npz'
    np.savez_compressed(out,exp_ids=np.array(exp_ids,dtype='<U8'),candidate_ids=np.array(CIDS),
        budgets=np.array(budgets),replicates=np.array([reps]),methods=np.array(['S0','S1','S2','S3','S4','S5','S6','S7']),
        metric_names=np.array(METRICS),sample_offsets=sample_offsets,sample_ids=sample_ids,
        sample_durations=sample_durations,draw_reps=draw_reps,draw_folds=draw_folds,
        draw_budgets=draw_budgets,metric_means=metric_means,selected_candidates=selected,
        seed_base=np.array(SC.SEED_BASE),config_hash=np.array(config_hash),timestamp_utc=np.array(cfg['selection_timestamp_utc']))
    (out.with_suffix('.config.json')).write_text(json.dumps({**cfg,'config_hash':config_hash},indent=1)+'\n')
    cfg8={'schema':'phase5_24.selection_duration_s8_decisions.v1','method':'S8','candidate_ids':CIDS,
          'core_config_hash':config_hash,'core_file_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
          'labels_file_sha256':SC.sha_file(a.labels_csv),
          'rule':'corpus WER on stored duration-budget calibration subset; ties lower CER; ties lower total word+char edits; ties lexicographic candidate_id',
          'persisted_before_evaluation':True,'selection_timestamp_utc':cfg['selection_timestamp_utc'],
          'exploratory':True}
    h8=hashlib.sha256(json.dumps(cfg8,sort_keys=True).encode()).hexdigest()
    out8=outdir/'selection_duration_s8_decisions_before_evaluation.npz'
    np.savez_compressed(out8,selected_s8=selected_s8,config_hash=np.array(h8),core_config_hash=np.array(config_hash),
                        timestamp_utc=np.array(cfg8['selection_timestamp_utc']))
    (out8.with_suffix('.config.json')).write_text(json.dumps({**cfg8,'config_hash':h8},indent=1)+'\n')
    nrec=np.diff(sample_offsets)
    print(json.dumps({'done':True,'n_draws':int(n_draws),'wall_s':round(time.time()-t0,2),
                      'duration_mean_range_s':[float(sample_durations.min()),float(sample_durations.max())],
                      'n_recordings_by_T':{str(T):{'min':int(nrec[draw_budgets==T].min()),'median':float(np.median(nrec[draw_budgets==T])),'max':int(nrec[draw_budgets==T].max())} for T in budgets},
                      's8_counts':{CIDS[int(i)]:int((selected_s8==i).sum()) for i in np.unique(selected_s8)}}))

if __name__=='__main__': main()
