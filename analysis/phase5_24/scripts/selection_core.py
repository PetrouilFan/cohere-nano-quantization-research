#!/usr/bin/env python3
"""Frozen Phase 5.24 configuration-selection core (S0-S7).

Strict separation: reads ONLY unlabelled metric tables (M1-M12 computed from physical
outputs, reference model outputs and audio-derived valid lengths) and opaque metadata/folds.
It never reads human reference transcripts, reference-derived word lengths, WER or word-edit
tables. It persists sampled calibration identities, metric means, selected candidates,
configuration hash and timestamp BEFORE any recognition-evaluation join.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
W = ROOT / 'phase5_24'
OUTDIR = W / '07_candidate_selection'
CIDS = ['S0_bm02','S0_b00','S0_bp02','S0_bp04','S0_bp06','S0_bp08',
        'S1_bm02','S1_b00','S1_bp02','S1_bp04','S1_bp06','S1_bp08']
LEX_CIDS = sorted(CIDS)  # lexicographic for frozen tie-breaking
METRICS = ['M1_full_mae','M2_valid_mae','M3_valid_rel_l2','M4_valid_cos_dist','M5_channel_norm_mae',
           'M6_kl','M7_js','M8_top1_disagree','M9_margin_violation','M10_eos_distortion',
           'M11_ref_nll_increase','M12_pseudo_disagreement']
BUDGETS = [8,16,32,64,128,256,500]
REPS = 1000
SEED_BASE = 52400
# selection rule -> metric key for S2-S7
METHOD_METRIC = {'S2':'M1_full_mae','S3':'M2_valid_mae','S4':'M3_valid_rel_l2',
                 'S5':'M6_kl','S6':'M8_top1_disagree','S7':'M12_pseudo_disagreement'}

def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def argmin_tiebreak(values, cids=CIDS):
    """Minimum value; values within 1e-12 relative/absolute treated as tied, choose lexicographically earlier id."""
    arr=np.asarray(values,dtype=np.float64)
    vmin=float(np.min(arr))
    tol=1e-12*max(1.0,abs(vmin))
    near=[i for i,v in enumerate(arr) if abs(float(v)-vmin)<=tol]
    best=min(near,key=lambda i:cids[i])
    return int(best)

def load_inputs(metrics_csv, metadata_csv):
    # strict schema whitelist for leakage isolation
    with open(metrics_csv,newline='',encoding='utf-8') as f:
        r=csv.DictReader(f); cols=r.fieldnames; rows=list(r)
    allowed={'exp_id'}|{f'{c}__{m}' for c in CIDS for m in METRICS}
    assert set(cols)<=allowed, f'unexpected metric-table columns: {sorted(set(cols)-allowed)}'
    exp_ids=[row['exp_id'] for row in rows]; N=len(rows)
    assert len(set(exp_ids))==N
    # arrange metrics array (N, C, M)
    M=np.empty((N,len(CIDS),len(METRICS)),dtype=np.float64)
    for i,row in enumerate(rows):
        for ci,c in enumerate(CIDS):
            for mi,m in enumerate(METRICS):
                v=float(row[f'{c}__{m}'])
                M[i,ci,mi]=v
    if not np.all(np.isfinite(M)):
        bad=[(METRICS[mi],CIDS[ci],exp_ids[i],float(M[i,ci,mi])) for i,ci,mi in zip(*np.where(~np.isfinite(M)))]
        raise SystemExit(f'non-finite metrics: {bad[:10]}')
    with open(metadata_csv,newline='',encoding='utf-8') as f:
        meta_rows=list(csv.DictReader(f))
    assert set(meta_rows[0].keys())<= {'exp_id','dataset','language','speaker_cluster','duration_s','fold'}, f'unexpected metadata columns {meta_rows[0].keys()}'
    meta={r['exp_id']:r for r in meta_rows}
    assert set(meta)==set(exp_ids), 'metadata/metric IDs mismatch'
    datasets=sorted({r['dataset'] for r in meta_rows})
    folds=np.array([int(meta[e]['fold']) for e in exp_ids],dtype=int)
    ds=np.array([meta[e]['dataset'] for e in exp_ids],dtype=object)
    dur=np.array([float(meta[e]['duration_s']) for e in exp_ids],dtype=np.float64)
    clusters=np.array([meta[e]['speaker_cluster'] for e in exp_ids],dtype=object)
    return exp_ids, M, datasets, ds, dur, folds, clusters

def quotas_largest_remainder(n_by_ds, B):
    total=sum(n_by_ds.values()); raw={d:B*n/total for d,n in n_by_ds.items()}
    q={d:int(math.floor(x)) for d,x in raw.items()}
    rem=B-sum(q.values())
    order=sorted(n_by_ds, key=lambda d: (-(raw[d]-q[d]), d))
    for d in order[:rem]: q[d]+=1
    return {d:min(q[d],n_by_ds[d]) for d in n_by_ds}

def sample_calibration_ids(pool_indices, ds, datasets, B, r, k):
    rng=np.random.default_rng(np.random.SeedSequence([SEED_BASE, r, k, B]))
    n_by={d:int(np.sum(ds[pool_indices]==d)) for d in datasets}
    q=quotas_largest_remainder(n_by,B)
    chosen=[]
    for d in datasets:
        idx=pool_indices[ds[pool_indices]==d]
        # stable ordering of opaque ids is already cohort order; ensure deterministic sorted
        idx=np.sort(idx)
        take=rng.choice(idx,size=q[d],replace=False)
        chosen.extend(int(x) for x in take)
    chosen=np.array(sorted(chosen),dtype=np.int32)
    assert len(chosen)==B and len(set(chosen.tolist()))==B
    return chosen

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--metrics-csv',default=str(OUTDIR/'selection_metrics_2048.csv'))
    ap.add_argument('--metadata-csv',default=str(OUTDIR/'selection_metadata_2048.csv'))
    ap.add_argument('--out',default=str(OUTDIR/'selection_decisions_before_evaluation.npz'))
    ap.add_argument('--replicates',type=int,default=REPS)
    ap.add_argument('--budgets',default=','.join(map(str,BUDGETS)))
    ap.add_argument('--max-draws',type=int,default=None)
    a=ap.parse_args()
    t0=time.time()
    budgets=[int(x) for x in a.budgets.split(',')]; reps=a.replicates
    exp_ids,M,datasets,ds,dur,folds,clusters=load_inputs(a.metrics_csv,a.metadata_csv)
    N=len(exp_ids); C=len(CIDS)
    # derive speaker-grouped folds supplied; verify disjoint cluster-fold mapping
    cluster_fold={}
    for f,cl in zip(folds,clusters):
        if cl in cluster_fold: assert cluster_fold[cl]==f, f'cluster split across folds: {cl}'
        cluster_fold[cl]=f
    fold_ids=sorted(set(folds.tolist())); assert fold_ids==[0,1,2,3,4], fold_ids
    # precompute metric means for draws
    draws=[]  # tuples (r,k,B,draweqid)
    n_draws=reps*len(fold_ids)*len(budgets)
    if a.max_draws: n_draws=min(n_draws,a.max_draws)
    sample_offsets=np.zeros(n_draws+1,dtype=np.int64)
    sample_ids_list=[]; sample_durations=np.zeros(n_draws,dtype=np.float64)
    draw_reps=np.zeros(n_draws,dtype=np.int16); draw_folds=np.zeros(n_draws,dtype=np.int8); draw_budgets=np.zeros(n_draws,dtype=np.int16)
    metric_means=np.zeros((n_draws,C,len(METRICS)),dtype=np.float32)
    selected=np.zeros((n_draws,8),dtype=np.uint8)  # S0-S7 order
    methods=['S0','S1','S2','S3','S4','S5','S6','S7']
    frozen_idx=CIDS.index('S0_b00')
    # seed for S1 per (r,k), independent of B
    s1_cache={}
    di=0
    for B in budgets:
        for k in fold_ids:
            pool=np.where(folds!=k)[0]
            for r in range(1,reps+1):
                if a.max_draws and di>=a.max_draws: break
                chosen=sample_calibration_ids(pool,ds,datasets,B,r,k)
                # sample_ids store cohort indices (sorted); identity recoverable via exp_ids
                sample_ids_list.append(chosen.astype(np.int32))
                sample_offsets[di+1]=sample_offsets[di]+len(chosen)
                sample_durations[di]=float(dur[chosen].sum())
                draw_reps[di]=r; draw_folds[di]=k; draw_budgets[di]=B
                vals=M[chosen].mean(axis=0)  # C x M
                metric_means[di]=vals.astype(np.float32)
                selected[di,0]=frozen_idx
                key=(r,k)
                if key not in s1_cache:
                    rng1=np.random.default_rng(np.random.SeedSequence([SEED_BASE,500000,r,k]))
                    s1_cache[key]=int(rng1.integers(0,C))
                selected[di,1]=s1_cache[key]
                for mi_out,meth in enumerate(['S2','S3','S4','S5','S6','S7']):
                    mi=METRICS.index(METHOD_METRIC[meth])
                    selected[di,2+mi_out]=argmin_tiebreak(vals[:,mi],CIDS)
                di+=1
            if a.max_draws and di>=a.max_draws: break
        if a.max_draws and di>=a.max_draws: break
    # trim arrays if max-draws
    n_draws=di
    sample_offsets=sample_offsets[:n_draws+1]; sample_durations=sample_durations[:n_draws]
    draw_reps=draw_reps[:n_draws]; draw_folds=draw_folds[:n_draws]; draw_budgets=draw_budgets[:n_draws]
    metric_means=metric_means[:n_draws]; selected=selected[:n_draws]
    sample_ids=np.concatenate(sample_ids_list) if sample_ids_list else np.zeros(0,dtype=np.int32)
    cfg={'schema':'phase5_24.selection_core_decisions.v1','methods_core':methods,'metrics':METRICS,
         'candidate_ids':CIDS,'budgets':budgets,'replicates':reps,'seed_base':SEED_BASE,
         'seed_scheme':'date_derived deterministic: calibration RNG=np.random.default_rng(np.random.SeedSequence([52400,r,k,B])) used sequentially over sorted datasets; S1 RNG=SeedSequence([52400,500000,r,k])',
         'sampling':'dataset-proportional largest-remainder quotas within calibration pool (clusters/folds excluded), sampled without replacement within each dataset sorted opaque IDs',
         'metric_table_sha256':sha_file(a.metrics_csv),'metadata_table_sha256':sha_file(a.metadata_csv),
         'leakage_isolation':'core reads only unlabelled metric columns and opaque metadata/fold/duration; no human transcript/reference-derived length/WER/edit field is accepted by whitelist',
         'persisted_before_evaluation':True,
         'selection_timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
    config_hash=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()
    np.savez_compressed(a.out,exp_ids=np.array(exp_ids,dtype='<U8'),candidate_ids=np.array(CIDS),
        budgets=np.array(budgets),replicates=np.array([reps]),methods=np.array(methods),
        metric_names=np.array(METRICS),sample_offsets=sample_offsets,sample_ids=sample_ids,
        sample_durations=sample_durations,draw_reps=draw_reps,draw_folds=draw_folds,
        draw_budgets=draw_budgets,metric_means=metric_means,selected_candidates=selected,
        seed_base=np.array(SEED_BASE),config_hash=np.array(config_hash),
        timestamp_utc=np.array(cfg['selection_timestamp_utc']))
    (Path(a.out).with_suffix('.config.json')).write_text(json.dumps({**cfg,'config_hash':config_hash},indent=1)+'\n')
    print(json.dumps({'done':True,'n_draws':int(n_draws),'sample_ids_total':int(len(sample_ids)),
                      'wall_s':round(time.time()-t0,2),'config_hash':config_hash,
                      'out':str(a.out)}))
if __name__=='__main__': main()
