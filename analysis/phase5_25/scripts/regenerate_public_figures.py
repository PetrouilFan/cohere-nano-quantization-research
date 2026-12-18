#!/usr/bin/env python3
"""Regenerate public Phase 5.25 data figures from public-safe aggregate CSV data."""
from __future__ import annotations
import argparse, csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3]
FD=ROOT/'results/phase5_25/figure_data'
BLUE='#0072B2'; ORANGE='#D55E00'; GREEN='#009E73'; GREY='#4D4D4D'; PURPLE='#CC79A7'; SKY='#56B4E9'; YELLOW='#E69F00'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.titlesize':9,'pdf.fonttype':42,'savefig.bbox':'tight'})
def save(fig,out,name):
    fig.savefig(out/f'{name}.pdf'); fig.savefig(out/f'{name}.png',dpi=150); plt.close(fig)
def fig2(out):
    rows=list(csv.DictReader((FD/'figure2_candidate_response.csv').open()))
    fig,axes=plt.subplots(1,3,figsize=(11,3.4))
    specs=[('valid_mae_mean','valid_mae_ci_low','valid_mae_ci_high','Valid-frame MAE (codes)','A. Valid-frame MAE'),
           ('hidden_rel_l2_mean','hidden_rel_l2_ci_low','hidden_rel_l2_ci_high','Hidden relative L2','B. Hidden relative L2'),
           ('wer_pct','wer_ci_low','wer_ci_high','WER (%)','C. Recognition')]
    for ax,(m,lo,hi,ylab,title) in zip(axes,specs):
        for sm,col,mk,lab in [('0',BLUE,'o','Original Softmax'),('1',ORANGE,'s','Corr (1/256-lattice)')]:
            rs=sorted([r for r in rows if r['softmax']==sm],key=lambda r:float(r['bias_delta']))
            xs=[float(r['bias_delta']) for r in rs]; ys=[float(r[m]) for r in rs]
            elo=[float(r[m])-float(r[lo]) for r in rs]; ehi=[float(r[hi])-float(r[m]) for r in rs]
            ax.errorbar(xs,ys,yerr=[elo,ehi],color=col,marker=mk,ms=4,capsize=2,label=lab,lw=1.2)
        ax.set_xlabel('Bias compensation'); ax.set_ylabel(ylab); ax.set_title(title); ax.grid(axis='y',alpha=.2)
    axes[0].legend(frameon=False,fontsize=7)
    fig.tight_layout(); save(fig,out,'figure2_candidate_response')
def fig3(out):
    rows=list(csv.DictReader((FD/'figure3_softmax_paired.csv').open()))
    biases=[-0.02,0.0,0.02,0.04,0.06,0.08]; y=np.arange(len(biases))
    fig,axes=plt.subplots(1,2,figsize=(10,4),sharey=True)
    specs=[('valid_mae_diff','valid_mae_diff_ci_low','valid_mae_diff_ci_high','Delta valid MAE (codes)','A. Numerical agreement'),
           ('wer_diff_pp','wer_diff_pp_ci_low','wer_diff_pp_ci_high','Delta WER (percentage points)','B. Recognition')]
    for ax,(m,lo,hi,xlab,title) in zip(axes,specs):
        for coh,color,mk,lab in [('full',ORANGE,'o','Complete cohort'),('failure_excluded',BLUE,'s','Failure-excluded')]:
            rs={float(r['bias_delta']):r for r in rows if r['cohort']==coh}
            xs=[float(rs[b][m]) for b in biases]
            elo=[float(rs[b][m])-float(rs[b][lo]) for b in biases]; ehi=[float(rs[b][hi])-float(rs[b][m]) for b in biases]
            ax.errorbar(xs,y,xerr=[elo,ehi],fmt=mk,color=color,ms=4,capsize=2,label=lab)
        ax.axvline(0,color=GREY,lw=.8); ax.set_yticks(y); ax.set_yticklabels([f'{b:+.2f}' if b else '0.00' for b in biases])
        ax.set_xlabel(xlab); ax.set_title(title); ax.grid(axis='x',alpha=.2)
    axes[0].set_ylabel('Bias compensation'); axes[0].legend(frameon=False,fontsize=7)
    fig.tight_layout(); save(fig,out,'figure3_softmax_paired')
def fig4(out):
    rows=list(csv.DictReader((FD/'figure4_selection_regret_budget.csv').open()))
    budgets=sorted({int(r['budget_recordings']) for r in rows})
    fig,ax=plt.subplots(figsize=(6.8,4))
    for code,col,mk,lab in [('S0',GREY,'o','Retain Frozen'),('S1','#777777','x','Random'),('S4',BLUE,'o','Hidden Rel-L2'),('S5',ORANGE,'s','TF-KL'),('S6',GREEN,'^','Top-1 disagree'),('S7',YELLOW,'D','Pseudo-WER'),('S8','#111111','v','Labelled WER')]:
        by={int(r['budget_recordings']):r for r in rows if r['method_code']==code}
        ax.plot(budgets,[float(by[b]['mean_regret_vs_fold_oracle_pp']) for b in budgets],color=col,marker=mk,ms=4,lw=1.2,label=lab)
    ax.set_xscale('log',base=2); ax.set_xticks(budgets); ax.set_xticklabels([str(b) for b in budgets])
    ax.set_xlabel('Calibration budget (recordings)'); ax.set_ylabel('Mean regret vs per-fold oracle (WER pp)'); ax.grid(axis='y',alpha=.2); ax.legend(frameon=False,fontsize=6.5,ncol=2)
    fig.tight_layout(); save(fig,out,'figure4_selection_regret_budget')
def fig5(out):
    rows=list(csv.DictReader((FD/'figure5_cost_vs_selection.csv').open()))
    fig,ax=plt.subplots(figsize=(7.5,4))
    for r in rows:
        x=float(r['measured_metric_analysis_wall_per_recording_s']); y=float(r['mean_wer_at_B128'])
        xp=x if x>0 else 0.5
        lo=float(r['wer_mc_ci_low']); hi=float(r['wer_mc_ci_high'])
        ax.errorbar([xp],[y],yerr=[[y-lo],[hi-y]],fmt='o',ms=5,capsize=2,label=r['method_label'])
        ax.annotate(r['method_label'],(xp,y),xytext=(4,4),textcoords='offset points',fontsize=6.5)
    ax.axvline(0.8,color=GREY,ls=':',lw=.8); ax.text(0.55,6.75,'0 s',fontsize=7)
    ax.set_xscale('log'); ax.set_xlim(0.4,120); ax.set_xlabel('Accumulated desktop metric-analysis worker-wall per recording (s; 0-cost at left)'); ax.set_ylabel('Mean WER at B=128 (%)'); ax.grid(axis='y',alpha=.2)
    fig.tight_layout(); save(fig,out,'figure5_cost_vs_selection')
def fig6(out):
    rows=list(csv.DictReader((FD/'figure6_rank_correlation.csv').open())); infl=list(csv.DictReader((FD/'figure6_influence.csv').open()))
    fig,(ax0,ax1)=plt.subplots(1,2,figsize=(11,4.3),gridspec_kw={'width_ratios':[1.6,1]})
    y=np.arange(len(rows))[::-1]
    for yy,r in zip(y,rows):
        ax0.errorbar([float(r['full_bootstrap_mean'])],[yy],xerr=[[float(r['full_bootstrap_mean'])-float(r['full_ci_low'])],[float(r['full_ci_high'])-float(r['full_bootstrap_mean'])]],fmt='o',color=BLUE,ms=4)
        ax0.errorbar([float(r['matched_excluded_bootstrap_mean'])],[yy],xerr=[[float(r['matched_excluded_bootstrap_mean'])-float(r['matched_ci_low'])],[float(r['matched_ci_high'])-float(r['matched_excluded_bootstrap_mean'])]],fmt='s',color=ORANGE,ms=4)
    ax0.set_yticks(y); ax0.set_yticklabels([r['metric'] for r in rows],fontsize=7); ax0.set_xlabel('Spearman with WER'); ax0.set_title('A. Rank agreement'); ax0.grid(axis='x',alpha=.2)
    cats=[('M3','single_failure','VF-A'),('M3','failure_union','VF-A+VF-B+VF-C'),('M3','single_dataset','VoxForge Greek'),('M3','single_dataset','CommonVoice17 Greek'),('M3','single_dataset','LibriSpeech')]
    vals=[]
    for mid,typ,scen in cats:
        hit=[float(r['delta_spearman_matched_vs_full']) for r in infl if r['metric_id']==mid and r['scenario_type']==typ and scen in r['scenario']]
        vals.append(hit[0] if hit else 0.0)
    ax1.bar(range(len(vals)),vals,color=[ORANGE if v>0 else BLUE for v in vals]); ax1.axhline(0,color=GREY,lw=.8)
    ax1.set_xticks(range(len(vals))); ax1.set_xticklabels(['VF-A','All 3','Excl. VF','Excl. CV','Excl. LS'],rotation=30,ha='right',fontsize=7)
    ax1.set_ylabel('Delta Spearman'); ax1.set_title('B. Influence (Hidden rel-L2)'); ax1.grid(axis='y',alpha=.2)
    fig.tight_layout(); save(fig,out,'figure6_rank_correlation')
def fig7(out):
    tr=list(csv.DictReader((FD/'figure7_failure_eos_trajectories.csv').open())); iv=list(csv.DictReader((FD/'figure7_failure_interventions.csv').open()))
    fig=plt.figure(figsize=(11,5.5)); gs=fig.add_gridspec(2,3,height_ratios=[1.4,1])
    for j,case in enumerate(['VF-A','VF-B','LS-A']):
        ax=fig.add_subplot(gs[0,j])
        for role,col in [('failing',ORANGE),('healthy',BLUE)]:
            rs=[r for r in tr if r['case_label']==case and r['role']==role]
            ax.plot([int(r['decision_index']) for r in rs],[float(r['p_eos_clipped_for_plot']) for r in rs],color=col,lw=1.1,label=role)
        ax.set_yscale('log'); ax.set_ylim(1e-12,1.6); ax.set_title(case); ax.set_xlabel('Decoder decision index'); ax.set_ylabel('P(EOS)'); ax.legend(frameon=False,fontsize=6); ax.grid(axis='y',alpha=.2)
    ax=fig.add_subplot(gs[1,:]); x=np.arange(len(iv)); w=.26
    for off,key,col,lab in [(-w,'failing_word_edits',ORANGE,'Failing'),(0,'forced_healthy_word_edits',GREEN,'Forced healthy exit'),(w,'healthy_word_edits',BLUE,'Healthy')]:
        ax.bar(x+off,[float(r[key]) for r in iv],w,color=col,label=lab)
    ax.set_xticks(x); ax.set_xticklabels([r['case_label'] for r in iv]); ax.set_ylabel('Word edits'); ax.set_title('Common-prefix intervention'); ax.legend(frameon=False,ncol=3,fontsize=7); ax.grid(axis='y',alpha=.2)
    fig.tight_layout(); save(fig,out,'figure7_failure_trajectories')
def figS1(out):
    rows=list(csv.DictReader((FD/'figureS1_fidelity_vs_wer.csv').open()))
    fig,axes=plt.subplots(1,3,figsize=(11,3.4))
    for ax,(m,title) in zip(axes,[('valid_mae','Valid-frame MAE'),('hidden_rel_l2','Hidden rel-L2'),('teacher_forced_kl','Teacher-forced KL')]):
        for sm,col,mk in [('0',BLUE,'o'),('1',ORANGE,'s')]:
            rs=[r for r in rows if r['softmax']==sm]
            ax.scatter([float(r[m]) for r in rs],[float(r['wer_pct']) for r in rs],color=col,marker=mk,s=25,label=('Orig' if sm=='0' else 'Corr'))
        ax.set_xlabel(title); ax.set_ylabel('WER (%)'); ax.grid(alpha=.2)
    axes[0].legend(frameon=False,fontsize=7); fig.tight_layout(); save(fig,out,'figureS1_fidelity_vs_wer')
def figS2(out):
    rows=list(csv.DictReader((FD/'figureS2_oracle_regret.csv').open()))
    fig,axes=plt.subplots(1,2,figsize=(9.5,3.6),sharey=True)
    for ax,pref in [(axes[0],'regret_vs_fold_oracle'),(axes[1],'regret_vs_global_fixed_oracle')]:
        y=np.arange(len(rows))[::-1]
        for yy,r in zip(y,rows):
            v=float(r[pref+'_pp']); lo=float(r[pref+'_predictive_ci95_low']); hi=float(r[pref+'_predictive_ci95_high'])
            ax.errorbar([v],[yy],xerr=[[v-lo],[hi-v]],fmt='o',ms=4,capsize=2)
        ax.axvline(0,color=GREY,lw=.8); ax.set_yticks(y); ax.set_yticklabels([r['method'] for r in rows],fontsize=7); ax.set_xlabel('WER regret (pp)'); ax.grid(axis='x',alpha=.2)
    axes[0].set_title('A. Per-fold oracle'); axes[1].set_title('B. Global fixed oracle')
    fig.tight_layout(); save(fig,out,'figureS2_oracle_regret')
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--out-dir',required=True); a=ap.parse_args()
    out=Path(a.out_dir); out.mkdir(parents=True,exist_ok=True)
    for fn in [fig2,fig3,fig4,fig5,fig6,fig7,figS1,figS2]: fn(out)
    print('regenerated',len(list(out.glob('*.pdf'))),'PDF figures in',out)
if __name__=='__main__': main()
