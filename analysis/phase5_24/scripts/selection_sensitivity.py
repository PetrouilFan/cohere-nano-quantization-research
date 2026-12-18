#!/usr/bin/env python3
"""Pre-specified candidate-family sensitivity analyses for Phase 5.24 configuration selection."""
from __future__ import annotations
import csv, json, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]; W=ROOT/'phase5_24'; SEL=W/'07_candidate_selection'
CIDS=['S0_bm02','S0_b00','S0_bp02','S0_bp04','S0_bp06','S0_bp08','S1_bm02','S1_b00','S1_bp02','S1_bp04','S1_bp06','S1_bp08']
METRICS=['M1_full_mae','M2_valid_mae','M3_valid_rel_l2','M4_valid_cos_dist','M5_channel_norm_mae',
         'M6_kl','M7_js','M8_top1_disagree','M9_margin_violation','M10_eos_distortion',
         'M11_ref_nll_increase','M12_pseudo_disagreement']
METHODS=['S0','S1','S2','S3','S4','S5','S6','S7','S8']
METHOD_METRIC={'S2':'M1_full_mae','S3':'M2_valid_mae','S4':'M3_valid_rel_l2','S5':'M6_kl','S6':'M8_top1_disagree','S7':'M12_pseudo_disagreement'}
BUDGETS=[8,16,32,64,128,256,500]; REPS=1000; SEED_BASE=52400; SEED_MC=52430; MC_B=2000

def argmin_sub(values, subset):
    # values aligned with subset candidate actual indices; lexicographic tie among ids
    vmin=float(np.min(values)); tol=1e-12*max(1.0,abs(vmin))
    cand=[subset[j] for j in range(len(subset)) if values[j]<=vmin+tol]
    return int(min(cand,key=lambda i:CIDS[i]))

def select_s8_sub(wsum,csum,rwsum,rcsum,subset):
    wer=np.array([wsum[i]/rwsum[i] if rwsum[i] else 0.0 for i in subset])
    cer=np.array([csum[i]/rcsum[i] if rcsum[i] else 0.0 for i in subset])
    tot=np.array([wsum[i]+csum[i] for i in subset])
    vmin=float(wer.min()); tol=1e-12*max(1.0,abs(vmin))
    cand=[j for j in range(len(subset)) if wer[j]<=vmin+tol]
    cmin=min(cer[j] for j in cand); tol2=1e-12*max(1.0,abs(cmin))
    cand=[j for j in cand if cer[j]<=cmin+tol2]
    emin=min(tot[j] for j in cand); tole=1e-12*max(1.0,abs(emin))
    cand=[j for j in cand if tot[j]<=emin+tole]
    return int(min((subset[j] for j in cand),key=lambda i:CIDS[i]))

def main():
    t0=time.time()
    zc=np.load(SEL/'selection_decisions_before_evaluation.npz',allow_pickle=False)
    z8=np.load(SEL/'selection_s8_decisions_before_evaluation.npz',allow_pickle=False)
    assert str(z8['core_config_hash'])==str(zc['config_hash'])
    exp_ids=[str(x) for x in zc['exp_ids']]; N=len(exp_ids)
    sample_offsets=zc['sample_offsets']; sample_ids=zc['sample_ids']; draw_reps=zc['draw_reps']; draw_folds=zc['draw_folds']; draw_budgets=zc['draw_budgets']
    metric_means=zc['metric_means']; D=len(draw_reps); C=len(CIDS); K=5; budgets=BUDGETS
    outcomes={r['exp_id']:r for r in csv.DictReader(open(SEL/'evaluation_outcomes_2048.csv',encoding='utf-8'))}
    wed=np.zeros((N,C)); ced=np.zeros((N,C)); rw=np.zeros((N,C)); rc=np.zeros((N,C))
    clusters=[]; datasets=[]; fold_map=json.load(open(W/'05_datasets/speaker_grouped_folds.json'))['fold_manifest']; folds=np.zeros(N,dtype=int)
    for i,eid in enumerate(exp_ids):
        r=outcomes[eid]
        for ci,c in enumerate(CIDS):
            wed[i,ci]=float(r[f'{c}_word_edits']); ced[i,ci]=float(r[f'{c}_char_edits'])
            rw[i,ci]=float(r[f'{c}_ref_words']); rc[i,ci]=float(r[f'{c}_ref_chars'])
        clusters.append(r['speaker_cluster']); datasets.append(r['dataset']); folds[i]=int(fold_map[eid])
    clusters=np.array(clusters); datasets=np.array(datasets); rw1=rw[:,0]; rc1=rc[:,0]
    cls=sorted(set(clusters.tolist())); G=len(cls); cidx={s:i for i,s in enumerate(cls)}; cl_idx=np.array([cidx[s] for s in clusters])
    cl_fold=np.zeros(G,dtype=int); cl_ds=np.empty(G,dtype=object)
    for g in range(G):
        m=cl_idx==g; cl_fold[g]=int(folds[m][0]); cl_ds[g]=datasets[m][0]
    cl_wed=np.zeros((G,C)); cl_ced=np.zeros((G,C)); cl_rw=np.zeros(G); cl_rc=np.zeros(G)
    np.add.at(cl_wed,cl_idx,wed); np.add.at(cl_ced,cl_idx,ced); np.add.at(cl_rw,cl_idx,rw1); np.add.at(cl_rc,cl_idx,rc1)
    fold_wed=np.zeros((K,C)); fold_ced=np.zeros((K,C)); fold_rw=np.zeros(K); fold_rc=np.zeros(K)
    for k in range(K):
        m=folds==k; fold_wed[k]=wed[m].sum(0); fold_ced[k]=ced[m].sum(0); fold_rw[k]=rw1[m].sum(); fold_rc[k]=rc1[m].sum()
    tot_rw=fold_rw.sum(); tot_rc=fold_rc.sum()
    # precompute S8 calibration sums for all draws once
    s8_wsum=np.zeros((D,C)); s8_csum=np.zeros((D,C)); s8_rwsum=np.zeros((D,C)); s8_rcsum=np.zeros((D,C))
    for di in range(D):
        idx=sample_ids[sample_offsets[di]:sample_offsets[di+1]]
        s8_wsum[di]=wed[idx].sum(0); s8_csum[di]=ced[idx].sum(0); s8_rwsum[di]=rw[idx].sum(0); s8_rcsum[di]=rc[idx].sum(0)
    subsets={
      'all12':list(range(12)),
      'exclude_negative_controls':[i for i,c in enumerate(CIDS) if '_bm02' not in c],
      'S0_layer_only':[i for i,c in enumerate(CIDS) if c.startswith('S0_')],
      'S1_layer_only':[i for i,c in enumerate(CIDS) if c.startswith('S1_')],
      'coarse_bias_grid':[i for i,c in enumerate(CIDS) if c.split('_')[1] in ('bm02','b00','bp04','bp08')],
      'plausible_non_control_coarse':[i for i,c in enumerate(CIDS) if c.split('_')[1] in ('b00','bp04','bp08')],
    }
    # MC bootstrap arrays shared across subsets (same seed/design as evaluate_selection)
    strata={}
    for g in range(G): strata.setdefault((int(cl_fold[g]),str(cl_ds[g])),[]).append(g)
    rng=np.random.default_rng(SEED_MC); Wmat=np.zeros((MC_B,G))
    for key in sorted(strata):
        gl=np.array(sorted(strata[key]),int); n=len(gl); Dd=rng.integers(0,n,size=(MC_B,n)); cnt=np.zeros((MC_B,n))
        np.add.at(cnt,(np.repeat(np.arange(MC_B),n),Dd.reshape(-1)),1.0); Wmat[:,gl]+=cnt
    r_t=rng.integers(0,REPS,size=MC_B)
    fb_wed=[]; fb_rw=[]
    for k in range(K):
        gk=np.where(cl_fold==k)[0]; w=Wmat[:,gk]; fb_wed.append(w@cl_wed[gk]); fb_rw.append(w@cl_rw[gk])
    den=sum(fb_rw)
    rows=[]; sens_json={'schema':'phase5_24.selection_sensitivity.v1','generated_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        'subsets':{s:{'candidate_ids':[CIDS[i] for i in idx]} for s,idx in subsets.items()},
        'methods':METHODS,'budgets':budgets,'mc_seed':SEED_MC,'mc_B':MC_B,'results':{},'primary_contrasts_B128':{}}
    # organize draw indices by budget,rep,fold once
    index=np.full((len(budgets),REPS,K),-1,dtype=int)
    for di in range(D):
        bi=budgets.index(int(draw_budgets[di])); index[bi,int(draw_reps[di])-1,int(draw_folds[di])]=di
    assert (index>=0).all()
    for sname,subset in subsets.items():
        sens_json['results'][sname]={}
        s8_sel=np.zeros(D,dtype=np.int16)
        for di in range(D): s8_sel[di]=select_s8_sub(s8_wsum[di],s8_csum[di],s8_rwsum[di],s8_rcsum[di],subset)
        s1_cache={}
        # per budget selected array R x K x 9
        for b in budgets:
            bi=budgets.index(b)
            sel=np.zeros((REPS,K,9),dtype=np.int16)
            for r in range(REPS):
                for k in range(K):
                    di=index[bi,r,k]
                    vals=metric_means[di]
                    sel[r,k,0]=CIDS.index('S0_b00')
                    key=(r,k)
                    if key not in s1_cache:
                        code=sum((i+1)*31**(j%4) for j,i in enumerate(subset))%1000003
                        rng1=np.random.default_rng(np.random.SeedSequence([SEED_BASE,600000,r,k,len(subset),code]))
                        s1_cache[key]=int(subset[int(rng1.integers(0,len(subset)))])
                    sel[r,k,1]=s1_cache[key]
                    for mi_out,meth in enumerate(['S2','S3','S4','S5','S6','S7']):
                        mi=METRICS.index(METHOD_METRIC[meth])
                        sel[r,k,2+mi_out]=argmin_sub(vals[subset,mi],subset)
                    sel[r,k,8]=s8_sel[di]
            # subset oracle per fold and global
            def best_sub_on(e,c,rwv,rcv):
                return argmin_sub(np.array([e[subset].mean() if False else (e[j]/rwv if rwv else 0.0) for j in subset]),subset)
            def best_wer_sub(weds,ceds,rwv,rcv):
                wers=weds[subset]/max(rwv,1e-12); cers=ceds[subset]/max(rcv,1e-12)
                vmin=float(wers.min()); tol=1e-12*max(1.0,abs(vmin)); cand=[j for j in range(len(subset)) if wers[j]<=vmin+tol]
                cmin=min(cers[j] for j in cand); tol2=1e-12*max(1.0,abs(cmin)); cand=[j for j in cand if cers[j]<=cmin+tol2]
                return int(min((subset[j] for j in cand),key=lambda i:CIDS[i]))
            s9=[best_wer_sub(fold_wed[k],fold_ced[k],fold_rw[k],fold_rc[k]) for k in range(K)]
            oracle_wer=100.0*sum(fold_wed[k,s9[k]] for k in range(K))/tot_rw
            glob=best_wer_sub(wed.sum(0),ced.sum(0),tot_rw,tot_rc); glob_wer=100.0*wed[:,glob].sum()/tot_rw
            point_num=np.zeros((REPS,9)); point_numc=np.zeros((REPS,9))
            for k in range(K):
                point_num += fold_wed[k][sel[:,k,:]]; point_numc += fold_ced[k][sel[:,k,:]]
            point_wer=100.0*point_num/tot_rw; point_cer=100.0*point_numc/tot_rc
            point_regret=point_wer-oracle_wer
            point_delta_f=point_wer-point_wer[:,0:1]; point_delta_s7=point_wer-point_wer[:,7:8]
            # MC only at B=128 for all subsets
            mc_budget={}
            if b==128:
                mc_num=np.zeros((MC_B,9))
                for k in range(K):
                    csel=sel[r_t,k,:]
                    mc_num += fb_wed[k][np.arange(MC_B)[:,None],csel]
                mc_wer=100.0*mc_num/den[:,None]
                # oracle bootstrap on subset
                mc_or_num=sum(fb_wed[k][:,s9[k]] for k in range(K))
                mc_or=100.0*mc_or_num/den
                mc_reg=mc_wer-mc_or[:,None]
                mc_df=mc_wer-mc_wer[:,0:1]; mc_ds7=mc_wer-mc_wer[:,7:8]
                for mi,meth in enumerate(METHODS):
                    mc_budget[meth]={'wer_mc_ci95':[float(np.quantile(mc_wer[:,mi],0.025)),float(np.quantile(mc_wer[:,mi],0.975))],
                        'regret_mc_ci95':[float(np.quantile(mc_reg[:,mi],0.025)),float(np.quantile(mc_reg[:,mi],0.975))],
                        'delta_vs_frozen_mc_ci95':[float(np.quantile(mc_df[:,mi],0.025)),float(np.quantile(mc_df[:,mi],0.975))],
                        'delta_vs_s7_mc_ci95':[float(np.quantile(mc_ds7[:,mi],0.025)),float(np.quantile(mc_ds7[:,mi],0.975))]}
                d54=point_wer[:,5]-point_wer[:,4]; d54mc=mc_wer[:,5]-mc_wer[:,4]
                d57=point_wer[:,5]-point_wer[:,7]; d57mc=mc_wer[:,5]-mc_wer[:,7]
                sens_json['primary_contrasts_B128'][sname]={'s5_minus_s4_mean_pp':float(d54.mean()),'s5_minus_s4_mc_ci95':[float(np.quantile(d54mc,0.025)),float(np.quantile(d54mc,0.975))],
                    's5_minus_s7_mean_pp':float(d57.mean()),'s5_minus_s7_mc_ci95':[float(np.quantile(d57mc,0.025)),float(np.quantile(d57mc,0.975))],
                    's4_minus_s7_mean_pp':float((point_wer[:,4]-point_wer[:,7]).mean())}
            bj={'budget':b,'subset':sname,'n_candidates':len(subset),'fold_oracle_candidates':{f'fold_{k}':CIDS[s9[k]] for k in range(K)},
                'fold_oracle_pooled_wer_pct':float(oracle_wer),'global_oracle_candidate':CIDS[glob],'global_oracle_wer_pct':float(glob_wer),
                'frozen_wer_pct':float(point_wer[:,0].mean()),'by_method':{}}
            for mi,meth in enumerate(METHODS):
                rec={'mean_wer_pct':float(point_wer[:,mi].mean()),'mean_cer_pct':float(point_cer[:,mi].mean()),
                     'mean_regret_pp':float(point_regret[:,mi].mean()),
                     'mean_delta_vs_frozen_pp':float(point_delta_f[:,mi].mean()),
                     'mean_delta_vs_s7_pp':float(point_delta_s7[:,mi].mean()),
                     'calibration_sd_wer':float(point_wer[:,mi].std(ddof=1)),
                     'prob_worse_than_frozen':float(np.mean([ (wed[:,c].sum()/tot_rw*100.0) > (point_wer[:,0].mean()) for c in sel[:,:,mi].reshape(-1).astype(int)]))}
                if b==128: rec.update(mc_budget[meth])
                bj['by_method'][meth]=rec
                rows.append({'subset':sname,'n_candidates':len(subset),'budget_recordings':b,'method':meth,
                    'mean_wer_pct':rec['mean_wer_pct'],'mean_regret_pp':rec['mean_regret_pp'],
                    'mean_delta_vs_frozen_pp':rec['mean_delta_vs_frozen_pp'],'mean_delta_vs_s7_pp':rec['mean_delta_vs_s7_pp'],
                    'calibration_sd_wer':rec['calibration_sd_wer'],'fold_oracle_wer_pct':float(oracle_wer),
                    'global_oracle_candidate':CIDS[glob],'global_oracle_wer_pct':float(glob_wer)})
            sens_json['results'][sname][str(b)]=bj
            print(json.dumps({'subset':sname,'budget':b,'oracle_wer':round(float(oracle_wer),4),
                's4_wer':round(float(point_wer[:,4].mean()),4),'s5_wer':round(float(point_wer[:,5].mean()),4),
                's7_wer':round(float(point_wer[:,7].mean()),4),'s8_wer':round(float(point_wer[:,8].mean()),4),
                's9_global':CIDS[glob]}),flush=True)
    with open(SEL/'SELECTION_SENSITIVITY.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    sens_json['wall_s']=round(time.time()-t0,2)
    (SEL/'SELECTION_SENSITIVITY.json').write_text(json.dumps(sens_json,indent=1)+'\n')
    print(json.dumps({'done':True,'wall_s':sens_json['wall_s']}))
if __name__=='__main__': main()
