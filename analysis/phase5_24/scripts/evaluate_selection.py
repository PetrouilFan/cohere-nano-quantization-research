#!/usr/bin/env python3
"""Join persisted Phase 5.24 selection decisions with held-out recognition evaluation outcomes.

Selection decisions were persisted before this join. Computes frozen protocol outcomes:
regret vs per-fold Oracle S9 and global fixed oracle, direct paired WER/CER differences vs
Frozen S0 and pseudo-transcript S7, selection frequencies/stability, candidate-level rank
agreement, calibration-draw spread, and paired Monte Carlo 95% CIs (2,000 draws sharing
calibration replicate and evaluation speaker-cluster bootstrap across methods).
"""
from __future__ import annotations
import argparse, csv, json, math, time
from collections import Counter
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]; W=ROOT/'phase5_24'; SEL=W/'07_candidate_selection'
CIDS=['S0_bm02','S0_b00','S0_bp02','S0_bp04','S0_bp06','S0_bp08','S1_bm02','S1_b00','S1_bp02','S1_bp04','S1_bp06','S1_bp08']
LEX_CIDS=sorted(CIDS)
METHODS=['S0','S1','S2','S3','S4','S5','S6','S7','S8']
METRICS=['M1_full_mae','M2_valid_mae','M3_valid_rel_l2','M4_valid_cos_dist','M5_channel_norm_mae',
         'M6_kl','M7_js','M8_top1_disagree','M9_margin_violation','M10_eos_distortion',
         'M11_ref_nll_increase','M12_pseudo_disagreement']
SEED_MC=52430; MC_B=2000

def sel_best(edits, cedits, rw, rc):
    wer=edits/rw if rw else 0.0; cer=cedits/rc if rc else 0.0
    vmin=float(np.min(wer)); tol=1e-12*max(1.0,abs(vmin))
    cand=[i for i in range(len(wer)) if wer[i]<=vmin+tol]
    cmin=min(cer[i] for i in cand); tol2=1e-12*max(1.0,abs(cmin))
    cand=[i for i in cand if cer[i]<=cmin+tol2]
    return int(min(cand,key=lambda i:CIDS[i]))

def q(x): return [float(np.quantile(x,0.025)),float(np.quantile(x,0.975))]
def r4(x): return None if x is None else float(round(float(x),6))

def spearman_kendall(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float); n=len(a)
    def ranks(v):
        order=np.argsort(v,kind='mergesort'); r=np.empty(n,float); i=0
        while i<n:
            j=i
            while j+1<n and v[order[j+1]]==v[order[i]]: j+=1
            avg=(i+j)/2.0+1.0
            for k in range(i,j+1): r[order[k]]=avg
            i=j+1
        return r
    ra=ranks(a); rb=ranks(b)
    if np.std(ra)==0 or np.std(rb)==0: rho=0.0
    else: rho=float(np.corrcoef(ra,rb)[0,1])
    conc=disc=ties=0
    for i in range(n):
        for j in range(i+1,n):
            da=a[i]-a[j]; db=b[i]-b[j]
            if da==0 or db==0: ties+=1
            elif da*db>0: conc+=1
            else: disc+=1
    tau=float((conc-disc)/max(1,conc+disc+ties))
    pairs=0; agree=0
    for i in range(n):
        for j in range(i+1,n):
            pairs+=1
            if (a[i]-a[j])*(b[i]-b[j])>0: agree+=1
    return {'spearman':rho,'kendall_tau_b':tau,'pairwise_agreement':agree/max(1,pairs),'n_pairs':pairs}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--core',default=str(SEL/'selection_decisions_before_evaluation.npz'))
    ap.add_argument('--s8',default=str(SEL/'selection_s8_decisions_before_evaluation.npz'))
    ap.add_argument('--outcomes',default=str(SEL/'evaluation_outcomes_2048.csv'))
    ap.add_argument('--folds',default=str(W/'05_datasets/speaker_grouped_folds.json'))
    ap.add_argument('--outdir',default=str(SEL))
    ap.add_argument('--mc-b',type=int,default=MC_B)
    a=ap.parse_args(); t0=time.time(); outdir=Path(a.outdir); outdir.mkdir(parents=True,exist_ok=True)
    zc=np.load(a.core,allow_pickle=False); z8=np.load(a.s8,allow_pickle=False)
    exp_ids=[str(x) for x in zc['exp_ids']]; N=len(exp_ids)
    assert str(z8['core_config_hash'])==str(zc['config_hash']), 'S8/core config mismatch'
    budgets=[int(x) for x in zc['budgets']]; reps=int(zc['replicates'][0])
    sample_offsets=zc['sample_offsets']; sample_ids=zc['sample_ids']; sample_durations=zc['sample_durations']
    draw_reps=zc['draw_reps']; draw_folds=zc['draw_folds']; draw_budgets=zc['draw_budgets']
    metric_means=zc['metric_means']; D=len(draw_reps)
    core_selected=zc['selected_candidates']; s8_selected=z8['selected_s8']
    K=5
    sel_by_budget={b:np.zeros((reps,K,9),dtype=np.int16) for b in budgets}
    for di in range(D):
        b=int(draw_budgets[di]); r=int(draw_reps[di])-1; k=int(draw_folds[di])
        sel_by_budget[b][r,k,0:8]=core_selected[di]
        sel_by_budget[b][r,k,8]=s8_selected[di]
    # coverage
    assert all((sel_by_budget[b]>=0).all() for b in budgets)
    # evaluation outcomes
    orows={r['exp_id']:r for r in csv.DictReader(open(a.outcomes,encoding='utf-8'))}
    assert set(orows)==set(exp_ids), 'outcomes/core exp_id mismatch'
    C=len(CIDS)
    wed=np.zeros((N,C)); ced=np.zeros((N,C)); rw=np.zeros((N,C)); rc=np.zeros((N,C))
    datasets=[]; clusters=[]; fold_map=json.load(open(a.folds))['fold_manifest']
    folds=np.zeros(N,dtype=int)
    for i,eid in enumerate(exp_ids):
        r=orows[eid]
        for ci,c in enumerate(CIDS):
            wed[i,ci]=float(r[f'{c}_word_edits']); ced[i,ci]=float(r[f'{c}_char_edits'])
            rw[i,ci]=float(r[f'{c}_ref_words']); rc[i,ci]=float(r[f'{c}_ref_chars'])
        datasets.append(r['dataset']); clusters.append(r['speaker_cluster']); folds[i]=int(fold_map[eid])
    for ci in range(1,C):
        assert np.array_equal(rw[:,ci],rw[:,0]) and np.array_equal(rc[:,ci],rc[:,0]), 'reference mismatch'
    rw1=rw[:,0]; rc1=rc[:,0]
    clusters=np.array(clusters); datasets=np.array(datasets)
    cls=sorted(set(clusters.tolist())); G=len(cls); cidx={s:i for i,s in enumerate(cls)}
    cl_idx=np.array([cidx[s] for s in clusters])
    # verify cluster belongs to single fold and dataset
    cl_fold=np.full(G,-1); cl_ds=np.empty(G,dtype=object)
    for g in range(G):
        m=cl_idx==g; fs=set(folds[m].tolist()); ds=set(datasets[m].tolist())
        assert len(fs)==1 and len(ds)==1,(g,fs,ds)
        cl_fold[g]=list(fs)[0]; cl_ds[g]=list(ds)[0]
    # cluster sums per candidate
    cl_wed=np.zeros((G,C)); cl_ced=np.zeros((G,C)); cl_rw=np.zeros(G); cl_rc=np.zeros(G)
    np.add.at(cl_wed,cl_idx,wed); np.add.at(cl_ced,cl_idx,ced)
    np.add.at(cl_rw,cl_idx,rw1); np.add.at(cl_rc,cl_idx,rc1)
    # fold-level point sums
    fold_wed=np.zeros((K,C)); fold_ced=np.zeros((K,C)); fold_rw=np.zeros(K); fold_rc=np.zeros(K)
    for k in range(K):
        m=folds==k; fold_wed[k]=wed[m].sum(axis=0); fold_ced[k]=ced[m].sum(axis=0)
        fold_rw[k]=rw1[m].sum(); fold_rc[k]=rc1[m].sum()
    tot_wed=fold_wed.sum(axis=0); tot_ced=fold_ced.sum(axis=0); tot_rw=fold_rw.sum(); tot_rc=fold_rc.sum()
    wer_c=100.0*tot_wed/tot_rw; cer_c=100.0*tot_ced/tot_rc
    # global fixed oracle and per-fold oracle S9
    glob_idx=sel_best(tot_wed,tot_ced,tot_rw,tot_rc)
    glob_wer=float(wer_c[glob_idx]); glob_cer=float(cer_c[glob_idx])
    s9_fold=[sel_best(fold_wed[k],fold_ced[k],fold_rw[k],fold_rc[k]) for k in range(K)]
    s9_num=sum(float(fold_wed[k,s9_fold[k]]) for k in range(K)); s9_den=float(tot_rw)
    oracle_wer=100.0*s9_num/s9_den
    s9_cernum=sum(float(fold_ced[k,s9_fold[k]]) for k in range(K)); oracle_cer=100.0*s9_cernum/tot_rc
    fold_best_wer=[float(100.0*fold_wed[k,s9_fold[k]]/fold_rw[k]) for k in range(K)]
    # MC bootstrap:
    # strata fold x dataset; sample clusters with replacement within each stratum
    strata={}
    for g in range(G):
        strata.setdefault((int(cl_fold[g]),str(cl_ds[g])),[]).append(g)
    rng=np.random.default_rng(SEED_MC); Bmc=a.mc_b
    Wmat=np.zeros((Bmc,G),dtype=np.float64)
    for key in sorted(strata):
        cl=np.array(sorted(strata[key]),dtype=int); n=len(cl)
        Dd=rng.integers(0,n,size=(Bmc,n))
        cnt=np.zeros((Bmc,n),dtype=np.float64)
        np.add.at(cnt,(np.repeat(np.arange(Bmc),n),Dd.reshape(-1)),1.0)
        Wmat[:,cl]+=cnt
    r_t=rng.integers(0,reps,size=Bmc)
    # fold-level bootstrap matrices
    fb_wed=[]; fb_ced=[]; fb_rw=[]; fb_rc=[]
    for k in range(K):
        gk=np.where(cl_fold==k)[0]; w=Wmat[:,gk]
        fb_wed.append(w @ cl_wed[gk]); fb_ced.append(w @ cl_ced[gk])
        fb_rw.append(w @ cl_rw[gk]); fb_rc.append(w @ cl_rc[gk])
    den_w=np.sum(fb_rw,axis=0); den_c=np.sum(fb_rc,axis=0)
    mc_glob_num_w=sum(fb_wed[k][:,glob_idx] for k in range(K))
    mc_glob_num_c=sum(fb_ced[k][:,glob_idx] for k in range(K))
    mc_glob_wer=100.0*mc_glob_num_w/den_w; mc_glob_cer=100.0*mc_glob_num_c/den_c
    mc_s9_num_w=sum(fb_wed[k][:,s9_fold[k]] for k in range(K))
    mc_s9_num_c=sum(fb_ced[k][:,s9_fold[k]] for k in range(K))
    mc_oracle_wer=100.0*mc_s9_num_w/den_w; mc_oracle_cer=100.0*mc_s9_num_c/den_c
    # candidate-level rank agreement from stored metric means at each budget
    ranking={}
    for bi,b in enumerate(budgets):
        idx=np.where(draw_budgets==b)[0]
        mean_metric=metric_means[idx].mean(axis=0)  # C x M
        ranking[str(b)]={}
        for mi,m in enumerate(METRICS):
            vals=mean_metric[:,mi]
            st=spearman_kendall(vals,wer_c)
            st['candidate_scores']={CIDS[ci]:r4(vals[ci]) for ci in range(C)}
            st['candidate_wer_pct']={CIDS[ci]:r4(wer_c[ci]) for ci in range(C)}
            st['metric_rank_ascending']=[CIDS[i] for i in np.argsort(vals,kind='mergesort')]
            st['wer_rank_ascending']=[CIDS[i] for i in np.argsort(wer_c,kind='mergesort')]
            ranking[str(b)][m]=st
    # per budget analyses
    all_rows=[]; stability_rows=[]; freq_rows=[]; regret={}; primary={}; cal_draws={}
    for b in budgets:
        idx_draw=np.where(draw_budgets==b)[0]
        sel=sel_by_budget[b]  # R x K x 9
        # point estimates across R stored calibration draws
        point_num=np.zeros((reps,9)); point_numc=np.zeros((reps,9))
        for k in range(K):
            point_num += fold_wed[k][sel[:,k,:]]
            point_numc += fold_ced[k][sel[:,k,:]]
        point_wer=100.0*point_num/tot_rw
        point_cer=100.0*point_numc/tot_rc
        point_regret=point_wer-oracle_wer
        point_regret_global=point_wer-glob_wer
        point_delta_frozen=point_wer-point_wer[:,0:1]
        point_delta_s7=point_wer-point_wer[:,7:8]
        # MC selected
        mc_num=np.zeros((Bmc,9)); mc_numc=np.zeros((Bmc,9))
        for k in range(K):
            csel=sel[r_t,k,:]  # Bmc x 9
            mc_num += fb_wed[k][np.arange(Bmc)[:,None],csel]
            mc_numc += fb_ced[k][np.arange(Bmc)[:,None],csel]
        mc_wer=100.0*mc_num/den_w[:,None]; mc_cer=100.0*mc_numc/den_c[:,None]
        mc_regret=mc_wer-mc_oracle_wer[:,None]
        mc_regret_global=mc_wer-mc_glob_wer[:,None]
        mc_delta_frozen=mc_wer-mc_wer[:,0:1]
        mc_delta_s7=mc_wer-mc_wer[:,7:8]
        mc_delta_s7_frozen=mc_wer[:,7]-mc_wer[:,0]
        # p within tolerance etc based point candidate WER
        for mi,meth in enumerate(METHODS):
            # selection frequency across R*K draws
            flat=sel[:,:,mi].reshape(-1); cnt=Counter(flat.tolist()); tot_events=len(flat)
            freqs={CIDS[ci]:cnt.get(ci,0)/tot_events for ci in range(C)}
            p_globalbest=freqs[CIDS[glob_idx]]
            p_foldbest=float(np.mean([sel[:,k,mi]==s9_fold[k] for k in range(K)]))
            sel_cands=flat.astype(int)
            p_within025=float(np.mean(wer_c[sel_cands] <= glob_wer+0.25+1e-12))
            p_within050=float(np.mean(wer_c[sel_cands] <= glob_wer+0.50+1e-12))
            p_worse_frozen=float(np.mean(wer_c[sel_cands] > float(wer_c[CIDS.index('S0_b00')])+1e-12))
            ranks=np.argsort(np.argsort(wer_c,kind='mergesort'),kind='mergesort')+1
            p_top3=float(np.mean(ranks[sel_cands] <= 3))
            probs=np.array([v for v in freqs.values() if v>0])
            entropy=float(-np.sum(probs*np.log(probs))) if len(probs)>1 else 0.0
            q025,q975=np.quantile(point_wer[:,mi],[0.025,0.975])
            row={
              'method':meth,'budget_recordings':b,'n_replicates':reps,
              'mean_wer_pct':float(point_wer[:,mi].mean()),'median_wer_pct':float(np.median(point_wer[:,mi])),
              'wer_calibration_sd':float(point_wer[:,mi].std(ddof=1)),
              'wer_calibration_q2.5':float(q025),'wer_calibration_q97.5':float(q975),
              'wer_mc_ci_low':float(np.quantile(mc_wer[:,mi],0.025)),'wer_mc_ci_high':float(np.quantile(mc_wer[:,mi],0.975)),
              'mean_regret_vs_fold_oracle_pp':float(point_regret[:,mi].mean()),
              'median_regret_pp':float(np.median(point_regret[:,mi])),
              'regret_mc_ci_low':float(np.quantile(mc_regret[:,mi],0.025)),
              'regret_mc_ci_high':float(np.quantile(mc_regret[:,mi],0.975)),
              'mean_regret_vs_global_oracle_pp':float(point_regret_global[:,mi].mean()),
              'mean_cer_pct':float(point_cer[:,mi].mean()),
              'cer_mc_ci_low':float(np.quantile(mc_cer[:,mi],0.025)),'cer_mc_ci_high':float(np.quantile(mc_cer[:,mi],0.975)),
              'mean_delta_wer_vs_frozen_pp':float(point_delta_frozen[:,mi].mean()),
              'delta_vs_frozen_mc_ci_low':float(np.quantile(mc_delta_frozen[:,mi],0.025)),
              'delta_vs_frozen_mc_ci_high':float(np.quantile(mc_delta_frozen[:,mi],0.975)),
              'mean_delta_wer_vs_s7_pp':float(point_delta_s7[:,mi].mean()),
              'delta_vs_s7_mc_ci_low':float(np.quantile(mc_delta_s7[:,mi],0.025)),
              'delta_vs_s7_mc_ci_high':float(np.quantile(mc_delta_s7[:,mi],0.975)),
              'prob_global_best':p_globalbest,'prob_fold_best':p_foldbest,
              'prob_within_0.25pp_best':p_within025,'prob_within_0.50pp_best':p_within050,
              'prob_worse_than_frozen':p_worse_frozen,'prob_top3':p_top3,
              'selection_entropy_nats':entropy,
              'selection_stability_iqr_wer_pp':float(q975-q025),
              'selection_stability_range_wer_pp':float(point_wer[:,mi].max()-point_wer[:,mi].min()),
              'mean_audio_duration_s':float(sample_durations[idx_draw].mean()),
              'median_audio_duration_s':float(np.median(sample_durations[idx_draw])),
              'mean_audio_duration_min':float(sample_durations[idx_draw].mean()/60.0),
              'human_labels_required':'yes' if meth=='S8' else 'no',
              'reference_model_required':'no' if meth in ('S0','S1','S8') else 'yes'
            }
            all_rows.append(row)
            stability_rows.append({'method':meth,'budget_recordings':b,'mean_wer_pct':row['mean_wer_pct'],
                'wer_calibration_sd':row['wer_calibration_sd'],'wer_calibration_q2.5':row['wer_calibration_q2.5'],
                'wer_calibration_q97.5':row['wer_calibration_q97.5'],'selection_stability_iqr_wer_pp':row['selection_stability_iqr_wer_pp'],
                'selection_stability_range_wer_pp':row['selection_stability_range_wer_pp'],
                'selection_entropy_nats':row['selection_entropy_nats'],'prob_global_best':p_globalbest,
                'prob_fold_best':p_foldbest,'prob_within_0.25pp_best':p_within025,'prob_worse_than_frozen':p_worse_frozen,
                'prob_top3':p_top3,
                **{f'freq_{c}':freqs[c] for c in CIDS}})
            freq_rows.append({'method':meth,'budget_recordings':b,**{f'freq_{c}':freqs[c] for c in CIDS}})
        regret[str(b)]={
          'fold_oracle_candidates':{f'fold_{k}':CIDS[s9_fold[k]] for k in range(K)},
          'fold_oracle_fold_wer_pct':{f'fold_{k}':fold_best_wer[k] for k in range(K)},
          'fold_oracle_pooled_wer_pct':oracle_wer,'fold_oracle_mc_ci95':q(mc_oracle_wer),
          'global_fixed_oracle_candidate':CIDS[glob_idx],'global_fixed_oracle_wer_pct':glob_wer,
          'global_fixed_oracle_mc_ci95':q(mc_glob_wer),
          'frozen_fixed_wer_pct':float(wer_c[CIDS.index('S0_b00')]),
          's7_point_mean_wer_pct':float(point_wer[:,7].mean()),
          'by_method':{meth:{'mean_wer_pct':float(point_wer[:,mi].mean()),
             'mean_regret_vs_fold_oracle_pp':float(point_regret[:,mi].mean()),
             'regret_vs_fold_oracle_mc_ci95':[float(np.quantile(mc_regret[:,mi],0.025)),float(np.quantile(mc_regret[:,mi],0.975))],
             'mean_regret_vs_global_oracle_pp':float(point_regret_global[:,mi].mean()),
             'regret_vs_global_oracle_mc_ci95':[float(np.quantile(mc_regret_global[:,mi],0.025)),float(np.quantile(mc_regret_global[:,mi],0.975))],
             'mean_delta_vs_frozen_pp':float(point_delta_frozen[:,mi].mean()),
             'delta_vs_frozen_mc_ci95':[float(np.quantile(mc_delta_frozen[:,mi],0.025)),float(np.quantile(mc_delta_frozen[:,mi],0.975))],
             'mean_delta_vs_s7_pp':float(point_delta_s7[:,mi].mean()),
             'delta_vs_s7_mc_ci95':[float(np.quantile(mc_delta_s7[:,mi],0.025)),float(np.quantile(mc_delta_s7[:,mi],0.975))]}
             for mi,meth in enumerate(METHODS)}}
        if b==128:
            d54=point_wer[:,5]-point_wer[:,4]; d54mc=mc_wer[:,5]-mc_wer[:,4]
            d57=point_wer[:,5]-point_wer[:,7]; d57mc=mc_wer[:,5]-mc_wer[:,7]
            d47=point_wer[:,4]-point_wer[:,7]; d47mc=mc_wer[:,4]-mc_wer[:,7]
            d78=point_wer[:,7]-point_wer[:,8]; d78mc=mc_wer[:,7]-mc_wer[:,8]
            primary={'budget':128,'contrast':'S5 (min M6 TF KL) vs S4 (min M3 valid hidden rel-L2)',
              'mean_delta_wer_pp':float(d54.mean()),'delta_wer_mc_ci95':q(d54mc),
              'calibration_sd_delta':float(d54.std(ddof=1)),
              's5_vs_s7':{'mean_delta_wer_pp':float(d57.mean()),'delta_wer_mc_ci95':q(d57mc)},
              's4_vs_s7':{'mean_delta_wer_pp':float(d47.mean()),'delta_wer_mc_ci95':q(d47mc)},
              's7_vs_s8':{'mean_delta_wer_pp':float(d78.mean()),'delta_wer_mc_ci95':q(d78mc)},
              'shared_mc_draws':Bmc,'mc_seed':SEED_MC,
              'note':'Point mean is average paired difference across 1,000 stored calibration draws evaluated on full fold sample; MC CI quantiles sample uniform stored replicate plus stratified cluster bootstrap of evaluation clusters within folds (shared across methods).'
            }
        cal_draws[str(b)]={'point_wer_by_replicate_by_method':{meth:[float(x) for x in point_wer[:,mi]] for mi,meth in enumerate(METHODS)}}
    # write SELECTION_RESULTS.csv
    if all_rows:
        fields=list(all_rows[0].keys())
        with open(outdir/'SELECTION_RESULTS.csv','w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(all_rows)
    with open(outdir/'SELECTION_STABILITY.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(stability_rows[0].keys())); w.writeheader(); w.writerows(stability_rows)
    with open(outdir/'SELECTION_SELECTED_FREQUENCIES.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(freq_rows[0].keys())); w.writeheader(); w.writerows(freq_rows)
    meta={'schema':'phase5_24.selection_evaluation.v1','generated_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
      'cohort':{'n':N,'clusters':G,'folds':K,'replicates':reps,'budgets':budgets},
      'selection_persistence':{'core_config_hash':str(zc['config_hash']),'core_timestamp_utc':str(zc['timestamp_utc']),
        's8_timestamp_utc':str(z8['timestamp_utc']),
        'evaluation_join_timestamp_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},
      'oracle':{'per_fold_candidates':{f'fold_{k}':CIDS[s9_fold[k]] for k in range(K)},
                'per_fold_pooled_wer_pct':oracle_wer,'global_fixed_candidate':CIDS[glob_idx],
                'global_fixed_wer_pct':glob_wer},
      'candidate_pooled_wer_pct':{CIDS[i]:float(wer_c[i]) for i in range(C)},
      'candidate_pooled_cer_pct':{CIDS[i]:float(cer_c[i]) for i in range(C)},
      'primary_contrast_B128':primary,
      'regret':regret,'ranking_by_metric':ranking,
      'mc':{'B':Bmc,'seed':SEED_MC,'stratification':'cluster bootstrap within fold x dataset strata, preserving all recordings and paired candidates; calibration replicate sampled uniformly from 1,000 stored replicates, shared across methods'},
      'wall_s':round(time.time()-t0,2)}
    (outdir/'REGRET_ANALYSIS.json').write_text(json.dumps(meta,indent=1)+'\n')
    np.savez_compressed(outdir/'selection_evaluation_draws.npz',**{f'{m}_wer':np.array([0]) for m in []}) if False else None
    # save calibration draw arrays in compact npz
    np.savez_compressed(outdir/'selection_point_draws.npz',budgets=np.array(budgets),
        methods=np.array(METHODS),wer=np.vstack([np.array([cal_draws[str(b)]['point_wer_by_replicate_by_method'][m] for m in METHODS]).T for b in budgets]).reshape(len(budgets),reps,9))
    print(json.dumps({'done':True,'wall_s':round(time.time()-t0,2),'n_rows':len(all_rows),
      'oracle_wer':oracle_wer,'global_oracle':CIDS[glob_idx],'global_wer':glob_wer,
      'primary':primary,'frozen_wer':float(wer_c[CIDS.index('S0_b00')])},indent=1))
if __name__=='__main__': main()
