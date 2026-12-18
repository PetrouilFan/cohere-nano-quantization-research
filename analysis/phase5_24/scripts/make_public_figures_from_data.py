#!/usr/bin/env python3
"""Regenerate public figures from results/phase5_24 aggregated data only."""
from __future__ import annotations
import csv, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parents[3]; RES=ROOT/'results/phase5_24'; OUT=RES/'generated_figures'; OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.5,'axes.titlesize':9.5,'axes.labelsize':8.5,
    'xtick.labelsize':7.5,'ytick.labelsize':7.5,'legend.fontsize':7.2,'figure.dpi':150,
    'savefig.bbox':'tight','axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
BLUE='#0072B2'; ORANGE='#D55E00'; GREEN='#009E73'; GREY='#4D4D4D'; PURPLE='#CC79A7'; SKY='#56B4E9'; YELLOW='#E69F00'
def save(fig,name):
    fig.savefig(OUT/f'{name}.pdf'); fig.savefig(OUT/f'{name}.png',dpi=300); plt.close(fig)
def load_candidates():
    nrows={r['candidate_id']:r for r in csv.DictReader((RES/'CANDIDATE_NUMERICAL_RESULTS.csv').open())}
    rrows={r['candidate_id']:r for r in csv.DictReader((RES/'CANDIDATE_RECOGNITION_RESULTS.csv').open())}
    out=[]
    for cid,r in nrows.items():
        rec=rrows[cid]
        d={'cid':cid,'S':int(str(r['softmax']).replace('S','')),'bias':float(r['bias_delta'])}
        for m in ['M1_full_mae','M2_valid_mae','M3_valid_rel_l2','M4_valid_cos_dist','M5_channel_norm_mae','M6_kl','M7_js','M8_top1_disagree','M9_margin_violation','M10_eos_distortion','M11_ref_nll_increase','M12_pseudo_disagreement']:
            d[m+'_mean']=float(r[m+'_mean']); d[m+'_lo']=float(r[m+'_ci_low']); d[m+'_hi']=float(r[m+'_ci_high'])
        d['wer']=float(rec['wer_pct']); d['wer_lo']=float(rec['wer_ci_low']); d['wer_hi']=float(rec['wer_ci_high'])
        d['cer']=float(rec['cer_pct']); d['edits']=int(rec['word_edits']); d['hit_limit']=int(rec['hit_limit_count'])
        out.append(d)
    biases=[-0.02,0.0,0.02,0.04,0.06,0.08]
    for d in out: d['ord']=(0 if d['S']==0 else 6)+biases.index(d['bias'])
    return sorted(out,key=lambda x:x['ord'])
def fig2(cands):
    labels=[c['cid'] for c in cands]; x=np.arange(len(cands)); colors=[BLUE if c['S']==0 else ORANGE for c in cands]
    fig,axes=plt.subplots(1,2,figsize=(11.8,4.0))
    for ax,m,title,ylabel in [(axes[0],'M2_valid_mae','A. Encoder numerical fidelity (M2; 95% CI)','Valid-frame raw-code MAE (codes)'),(axes[1],'wer','B. Recognition (WER; 95% cluster CI)','Word error rate (%)')]:
        y=[c[m] if m=='wer' else c[m+'_mean'] for c in cands]
        err=np.array([[(c['wer'] if m=='wer' else c[m+'_mean'])-(c['wer_lo'] if m=='wer' else c[m+'_lo']) for c in cands],[(c['wer_hi'] if m=='wer' else c[m+'_hi'])-(c['wer'] if m=='wer' else c[m+'_mean']) for c in cands]])
        bars=ax.bar(x,y,color=colors,alpha=0.85); ax.errorbar(x,y,yerr=err,fmt='none',ecolor='#222222',elinewidth=0.8,capsize=2)
        imin=int(np.argmin(y)); bars[imin].set_edgecolor('black'); bars[imin].set_linewidth(1.8)
        ax.set_ylabel(ylabel); ax.set_title(title); ax.set_xticks(x); ax.set_xticklabels(labels,rotation=45,ha='right')
        if m=='wer':
            fro=labels.index('S0_b00'); ax.axhline(cands[fro]['wer'],color=GREY,ls='--',lw=0.9)
    handles=[Line2D([0],[0],marker='s',color='w',markerfacecolor=BLUE,markersize=7,label='S0 original Softmax'),Line2D([0],[0],marker='s',color='w',markerfacecolor=ORANGE,markersize=7,label='S1 corrected Softmax'),Line2D([0],[0],color=GREY,ls='--',lw=0.9,label='Frozen S0_b00 reference')]
    fig.legend(handles=handles,loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(0.5,-0.02)); fig.tight_layout(rect=(0,0.06,1,1)); save(fig,'figure2_candidate_numerical_recognition')
def fig3(cands):
    fig,axes=plt.subplots(1,3,figsize=(13.2,3.8))
    for ax,(m,title) in zip(axes,[('M3_valid_rel_l2','A. Encoder valid hidden rel-L2'),('M6_kl','B. Teacher-forced KL (nats)'),('wer','C. Word error rate (%)')]):
        for S,col,mk,lab in [(0,BLUE,'o','S0 original'),(1,ORANGE,'s','S1 corrected')]:
            cs=sorted([c for c in cands if c['S']==S],key=lambda z:z['bias']); xs=[c['bias'] for c in cs]
            ys=[c['wer'] if m=='wer' else c[m+'_mean'] for c in cs]
            lo=[c['wer_lo'] if m=='wer' else c[m+'_lo'] for c in cs]; hi=[c['wer_hi'] if m=='wer' else c[m+'_hi'] for c in cs]
            ax.errorbar(xs,ys,yerr=[np.array(ys)-np.array(lo),np.array(hi)-np.array(ys)],color=col,marker=mk,ms=4,elinewidth=0.8,capsize=2,label=lab,lw=1.4)
        ax.set_xlabel('Bias compensation (output-code units)'); ax.set_title(title); ax.set_xticks([-0.02,0,0.02,0.04,0.06,0.08]); ax.grid(axis='y',alpha=0.18,lw=0.5)
    axes[0].legend(frameon=False,loc='best'); fig.tight_layout(); save(fig,'figure3_bias_response_curves')
def fig4(cands):
    from scipy.stats import spearmanr
    fig,axes=plt.subplots(1,3,figsize=(12.8,3.9))
    for ax,(m,title) in zip(axes,[('M2_valid_mae','A. Valid raw-code MAE'),('M3_valid_rel_l2','B. Valid hidden rel-L2'),('M6_kl','C. Teacher-forced KL')]):
        xs=np.array([c[m+'_mean'] for c in cands]); ys=np.array([c['wer'] for c in cands])
        for S,col,mk in [(0,BLUE,'o'),(1,ORANGE,'s')]:
            idx=[i for i,c in enumerate(cands) if c['S']==S]; ax.scatter(xs[idx],ys[idx],c=col,marker=mk,s=38,label=f'S{S}',zorder=3,edgecolor='white',linewidth=0.5)
        for i,c in enumerate(cands):
            if c['cid'] in ('S0_bp06','S1_bp06','S0_b00','S1_bp04','S1_bp02','S0_bp04'): ax.annotate(c['cid'],(xs[i],ys[i]),xytext=(4,3),textcoords='offset points',fontsize=6.2,color='#333333')
        rho,_=spearmanr(xs,ys); ax.set_xlabel(m); ax.set_ylabel('WER (%)'); ax.set_title(f'{title}\nSpearman ρ={rho:.2f}'); ax.grid(alpha=0.15,lw=0.5)
    axes[0].legend(frameon=False,fontsize=7); fig.tight_layout(); save(fig,'figure4_fidelity_vs_recognition')
def load_sel():
    rows=list(csv.DictReader((RES/'SELECTION_RESULTS.csv').open())); return rows,{(r['method'],int(r['budget_recordings'])):r for r in rows}
def fig5():
    rows,by=load_sel(); budgets=[8,16,32,64,128,256,500]
    specs=[('S0',GREY,'o','S0 retain Frozen'),('S1','#888888','x','S1 random'),('S4',BLUE,'o','S4 M3 rel-L2'),('S5',ORANGE,'s','S5 M6 TF-KL'),('S6',GREEN,'^','S6 M8 top-1 dis'),('S7',PURPLE,'D','S7 M12 pseudo'),('S8',SKY,'v','S8 human labels')]
    fig,ax=plt.subplots(figsize=(7.2,4.3))
    for meth,col,mk,lab in specs:
        ys=[float(by[(meth,b)]['mean_regret_vs_fold_oracle_pp']) for b in budgets]; ax.plot(budgets,ys,color=col,marker=mk,ms=4,lw=1.3,label=lab)
    for meth,col in [('S5',ORANGE),('S4',BLUE)]:
        ax.fill_between(budgets,[float(by[(meth,b)]['regret_mc_ci_low']) for b in budgets],[float(by[(meth,b)]['regret_mc_ci_high']) for b in budgets],color=col,alpha=0.09)
    ax.set_xscale('log',base=2); ax.set_xticks(budgets); ax.set_xticklabels([str(b) for b in budgets]); ax.set_xlabel('Unlabelled calibration budget (recordings)'); ax.set_ylabel('Mean regret vs per-fold oracle (pp)')
    ax.axvline(128,color='#333333',ls=':',lw=0.8); ax.set_ylim(0,0.72); ax.grid(axis='y',alpha=0.18,lw=0.5); ax.legend(frameon=False,ncol=2,loc='upper right',fontsize=6.8); fig.tight_layout(); save(fig,'figure5_selection_regret_budget')
def fig6():
    rows,by=load_sel(); costs={r['method']:r for r in csv.DictReader((RES/'SELECTION_COSTS.csv').open())}
    fig,ax=plt.subplots(figsize=(7.3,4.4)); specs=[('S0',GREY,'o','S0 retain Frozen'),('S1','#888888','x','S1 random'),('S4',BLUE,'o','S4 M3 rel-L2'),('S5',ORANGE,'s','S5 M6 TF-KL'),('S6',GREEN,'^','S6 M8 top-1 dis'),('S7',PURPLE,'D','S7 M12 pseudo'),('S8',SKY,'v','S8 human labels')]
    for meth,col,mk,lab in specs:
        cost=float(costs[meth]['measured_metric_analysis_wall_per_recording_s']); xplot=max(cost,0.02); wer=float(by[(meth,128)]['mean_wer_pct']); ax.scatter([xplot],[wer],c=col,marker=mk,s=55,zorder=3)
        if meth in ('S5','S6','S7','S8'):
            target={'S5':(1.5,5.775),'S6':(6.0,5.935),'S7':(1.5,5.895),'S8':(1.5,5.755)}[meth]; ax.annotate(lab,(xplot,wer),xytext=target,textcoords='data',fontsize=6.8,arrowprops=dict(arrowstyle='->',lw=0.6,color=col),color=col,va='center')
        else: ax.annotate(lab,(xplot,wer),xytext=({'S0':(4,-6),'S1':(4,6),'S4':(4,4)}[meth]),textcoords='offset points',fontsize=6.8,color='#333333')
    ax.axhline(5.492,color=GREEN,ls=':',lw=0.8); ax.axhline(6.1335,color=GREY,ls='--',lw=0.8); ax.set_xscale('log'); ax.set_xlim(0.015,200)
    ax.set_xlabel('Measured metric-analysis cost per recording (s; log scale)'); ax.set_ylabel('Mean selected WER at B=128 (%)'); ax.set_title('Measurement cost versus selection performance'); ax.grid(alpha=0.18,lw=0.5); fig.tight_layout(); save(fig,'figure6_cost_vs_selection')
def fig7():
    rows=list(csv.DictReader((RES/'figure_data/figure7_failure_eos_trajectories.csv').open()))
    cases=[('VF-A','G3 loop'),('VF-B','Frozen loop'),('LS-A','G3 single-token run')]
    fig,axes=plt.subplots(1,3,figsize=(12.8,3.8))
    for ax,(label,desc) in zip(axes,cases):
        k=None
        for role,col in [('failing',ORANGE),('healthy',BLUE)]:
            rr=[r for r in rows if r['case_label']==label and r['role']==role]; rr.sort(key=lambda x:int(x['decision_index']))
            idx=np.array([int(r['decision_index']) for r in rr]); pe=np.array([float(r['p_eos_clipped_for_plot']) for r in rr]); ax.plot(idx,np.maximum(pe,1e-12),color=col,lw=1.4,label=f"{role} ({rr[0]['cell']})")
            if k is None: k=int(rr[0]['common_prefix_len'])
        ax.axvline(k,color=GREY,ls='--',lw=0.8); ax.set_yscale('log'); ax.set_ylim(1e-12,1.6); ax.set_xlabel('Decoder decision index'); ax.set_ylabel('P(EOS) at greedy step'); ax.set_title(f'{label}: {desc}\n(common prefix {k} tokens)'); ax.grid(axis='y',alpha=0.18,lw=0.5); ax.legend(frameon=False,fontsize=6.5,loc='lower left')
    fig.tight_layout(); save(fig,'figure7_failure_eos_trajectories')
def figS1():
    rows=list(csv.DictReader((RES/'figure_data/figureS1_phase5_23_four_candidate_factorial.csv').open()))
    fig,axes=plt.subplots(1,2,figsize=(9.2,3.6))
    for ax,title,key in [(axes[0],'A. Valid-frame MAE (4,539 recordings)','valid_mae'),(axes[1],'B. WER % (4,539 recordings)','wer_pct')]:
        vals=[float(r[key]) for r in rows]; ax.bar(range(4),vals,color=[GREY,BLUE,ORANGE,GREEN],alpha=0.85); ax.set_xticks(range(4)); ax.set_xticklabels([r['candidate'] for r in rows]); ax.set_title(title)
        for i,v in enumerate(vals): ax.text(i,v,f'{v:.3f}',ha='center',va='bottom',fontsize=7)
    fig.tight_layout(); save(fig,'figureS1_phase5_23_four_candidate_factorial')
if __name__=='__main__':
    c=load_candidates(); fig2(c); fig3(c); fig4(c); fig5(); fig6(); fig7(); figS1(); print('public figures regenerated in',OUT)
