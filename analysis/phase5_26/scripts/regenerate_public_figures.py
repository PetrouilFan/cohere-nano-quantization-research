#!/usr/bin/env python3
"""Regenerate four public Phase 5.26 figures from public-safe data (not byte-identical to manuscript vectors)."""
from pathlib import Path
import csv, json, argparse
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT / 'results' / 'phase5_26'
FD = RES / 'figure_data'
C_S0 = '#2B6CB0'; C_S1 = '#C05621'; C_HI = '#1A365D'; C_BAD = '#A0AEC0'
plt.rcParams.update({'font.size':8.5,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})

def disp(c):
    if c=='S0_b00': return 'Orig 0.00 (Frozen)'
    if c=='S0_bp06': return 'Orig +0.06'
    if c=='S1_bp06': return 'Corr +0.06'
    s='Orig' if c.startswith('S0') else 'Corr'; tok=c.split('b')[-1]
    return f"{s} {float(tok.replace('m','-').replace('p','+'))/100:+.2f}"

def save(fig,out,name):
    fig.savefig(out/f'{name}.pdf'); fig.savefig(out/f'{name}.png'); plt.close(fig)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out-dir',required=True); out=Path(ap.parse_args().out_dir); out.mkdir(parents=True,exist_ok=True)
    # Figure 1
    cands=list(csv.DictReader((FD/'figure1_candidate_distinguishability.csv').open()))
    cands=sorted(cands,key=lambda r:float(r['wer_pct']))
    y=np.arange(len(cands))[::-1]
    fig,axs=plt.subplots(1,2,figsize=(7.25,3.2),gridspec_kw={'width_ratios':[1.55,1]})
    ax=axs[0]
    for yi,r in zip(y,cands):
        w=float(r['wer_pct']); lo=float(r['ci_low']); hi=float(r['ci_high']); c=C_S0 if r['family']=='S0' else C_S1
        res=r['resolved_from_best_holm11']=='true'
        ax.errorbar(w,yi,xerr=[[w-lo],[hi-w]],fmt='none',ecolor=c,capsize=2)
        ax.plot(w,yi,'o',ms=5,mfc=('white' if res else c),mec=c)
    ax.axvline(5.6100,ls='--',c='0.3'); ax.set_yticks(y); ax.set_yticklabels([disp(r['candidate_id']) for r in cands]); ax.set_xlabel('Pooled WER (%) with 95% cluster-bootstrap CI')
    ax=axs[1]
    ax.barh(y,[float(r['winner_bootstrap_freq'])*100 for r in cands],color=[C_S0 if r['family']=='S0' else C_S1 for r in cands])
    ax.set_yticks([]); ax.set_xlabel('Bootstrap probability of being best (%)')
    fig.tight_layout(); save(fig,out,'figure1_candidate_distinguishability')
    # Figure 2
    fail=list(csv.DictReader((FD/'figure2_failure_influence.csv').open()))
    fs=json.loads((RES/'FAILURE_SYNTHESIS.json').read_text())
    fig,axs=plt.subplots(1,2,figsize=(7.25,3.0),gridspec_kw={'width_ratios':[1.15,1]})
    ax=axs[0]
    for r in fail:
        cid=r['candidate_id']; y0=float(r['wer_complete']); y1=float(r['wer_failure_excluded'])
        col=C_HI if cid=='S1_bp06' else (C_S1 if cid=='S0_bp06' else C_BAD)
        ax.plot([0,1],[y0,y1],'-o',ms=3,color=col,lw=2 if cid in ('S0_bp06','S1_bp06') else 1)
    ax.set_xticks([0,1]); ax.set_xticklabels(['Complete\n(N=2,048)','Failure-excluded\n(N=2,045)']); ax.set_ylabel('Pooled WER (%)')
    ax=axs[1]
    gap=fs['gap_s0_bp06_minus_s1_bp06']; comp={c['case_label']:c['gap_contribution_word_edits'] for c in gap['components']}
    vals=[gap['complete_word_edits_gap'],comp['VF-A'],comp['VF-B'],comp['VF-C'],gap['failure_excluded_word_edits_gap']]
    run=vals[0]; ax.bar(0,vals[0],color=C_HI)
    for i in [1,2,3]:
        v=vals[i]; ax.bar(i,v,bottom=run-v,color=C_S1); run-=v
    ax.bar(4,vals[4],color=C_S0); ax.set_xticks(range(5)); ax.set_xticklabels(['Complete','VF-A','VF-B','VF-C','After'],rotation=0); ax.set_ylabel('Word-edit gap (Orig +0.06 - Corr +0.06)')
    fig.tight_layout(); save(fig,out,'figure2_failure_influence')
    # Figure 3
    cost=list(csv.DictReader((FD/'figure3_cost_vs_selection.csv').open()))
    budget=list(csv.DictReader((FD/'figure3_calibration_budget.csv').open()))
    fig,axs=plt.subplots(1,2,figsize=(7.25,3.1))
    ax=axs[0]
    for r in cost:
        if r['method_code'] not in [f'S{i}' for i in range(9)]: continue
        x=float(r['measured_metric_analysis_wall_per_recording_s']); yv=float(r['mean_wer_at_B128'])
        ax.plot(x,yv,'o',ms=5,color=C_S1 if r['method_code']=='S8' else C_S0)
        ax.annotate(r['method_code'],(x,yv),xytext=(4,3),textcoords='offset points',fontsize=7)
    ax.axhline(5.492,ls=':',c='0.5'); ax.axhline(5.610,ls='--',c='0.5')
    ax.set_xscale('symlog',linthresh=1.0); ax.set_xticks([0,2.35,62.85,70.12]); ax.set_xticklabels(['0','2.35','62.85','70.12'])
    ax.set_xlabel('Desktop metric-analysis cost (s/recording)'); ax.set_ylabel('Selected WER at B=128 (%)')
    ax=axs[1]
    for m,lab in [('S1','Random'),('S4','Hidden Rel-L2'),('S5','TF-KL'),('S7','Pseudo-WER'),('S8','Labelled WER')]:
        pts=sorted((int(r['budget_recordings']),float(r['prob_within_0_25pp_of_empirical_best'])) for r in budget if r['method']==m)
        ax.plot([p[0] for p in pts],[p[1] for p in pts],'-o',ms=3,label=lab)
    ax.set_xscale('log',base=2); ax.set_xlabel('Calibration recordings B'); ax.set_ylabel('P(within 0.25 pp of empirical best)'); ax.legend(frameon=False,fontsize=6.5)
    fig.tight_layout(); save(fig,out,'figure3_selection_cost_budget')
    # Figure 4
    sim=list(csv.DictReader((FD/'figure4_selection_power.csv').open()))
    fig,axs=plt.subplots(1,2,figsize=(7.25,3.0))
    for ax,pl,title in [(axs[0],'top_vs_numerical_optimum','Corr +0.06 vs Orig +0.06'),(axs[1],'top_vs_near_tied','Corr +0.06 vs Corr +0.02')]:
        for s in ['0.25','0.5','1.0']:
            pts=sorted((int(r['budget_recordings']),float(r['prob_selecting_truly_better_candidate'])) for r in sim if r['pair_label']==pl and float(r['cluster_scale'])==1.0 and abs(float(r['simulated_true_advantage_pp'])-float(s))<1e-9)
            ax.plot([p[0] for p in pts],[p[1] for p in pts],'-o',ms=3,label=f's = {float(s):.2f} pp')
        ax.set_xscale('log',base=2); ax.set_xlabel('Calibration recordings B'); ax.set_ylabel('P(favoring truly better candidate)'); ax.set_title(title); ax.legend(frameon=False,fontsize=6.5)
    fig.tight_layout(); save(fig,out,'figure4_selection_power')
    print('regenerated 4 public Phase 5.26 figures in',out)

if __name__=='__main__': main()
