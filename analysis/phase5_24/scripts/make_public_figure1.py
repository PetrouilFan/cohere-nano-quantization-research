#!/usr/bin/env python3
"""Phase 5.24 reproducible publication figures (main Figures 1-7 + supplementary).
Writes vector PDF/SVG and 300-dpi PNG to 10_figures and 11_manuscript/figures.
Only public-safe aggregate/measurement data are read; no raw audio/transcripts/private paths.
"""
from __future__ import annotations
import csv, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[3]
FIG = ROOT/'results/phase5_24/generated_figures'; MSFIG = FIG
FIG.mkdir(parents=True, exist_ok=True); MSFIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({
    'font.family':'DejaVu Sans','font.size':9,'axes.titlesize':10,'axes.labelsize':9,
    'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'figure.dpi':150,
    'savefig.bbox':'tight','axes.spines.top':False,'axes.spines.right':False,
    'pdf.fonttype':42,'ps.fonttype':42,
})
# colorblind-friendly Okabe-Ito derived palette
BLUE='#0072B2'; ORANGE='#D55E00'; GREEN='#009E73'; GREY='#4D4D4D'; PURPLE='#CC79A7'; SKY='#56B4E9'; YELLOW='#E69F00'

def save(fig, name):
    for d in (FIG, MSFIG):
        d.mkdir(parents=True, exist_ok=True)
        fig.savefig(d/f'{name}.pdf')
        fig.savefig(d/f'{name}.svg')
        fig.savefig(d/f'{name}.png', dpi=300)
    plt.close(fig)

def box(ax,x,y,w,h,text,edge='#333333',face='white',fs=7.2,lw=1.0):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.008,rounding_size=0.018',
                 linewidth=lw,edgecolor=edge,facecolor=face))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=fs,wrap=True)

def arrow(ax,p1,p2,color='#333333',lw=1.0,ls='-'):
    ax.add_patch(FancyArrowPatch(p1,p2,arrowstyle='-|>',mutation_scale=9,linewidth=lw,
                 color=color,linestyle=ls,shrinkA=2,shrinkB=2))

def fig1():
    fig, ax = plt.subplots(figsize=(12.0,6.3))
    ax.set_xlim(0,1); ax.set_ylim(0,1); ax.axis('off')
    ax.text(0.01,0.975,'A. Reference systems and physical candidate evaluation',fontsize=10,fontweight='bold',va='top')
    box(ax,0.012,0.76,0.145,0.145,'Audio + language tag\n2,048 primary recordings\nblocks B000-B015\nexternal datasets',face='#E8F1FA',fs=6.7)
    box(ax,0.175,0.76,0.145,0.145,'Frozen frontend\nx0_q, attn_mask_q,\nconv_mask_q; valid frames',face='#E8F1FA',fs=6.7)
    arrow(ax,(0.157,0.832),(0.175,0.832))
    box(ax,0.345,0.745,0.205,0.17,'12 physically evaluated candidates\nS0 original / S1 corrected Softmax\nbias -0.02, 0, +0.02, +0.04, +0.06, +0.08\nDragon Q6A QNN EPContext\n1 partition, 0 CPU nodes',edge=BLUE,face='#F3F8FC',fs=6.5,lw=1.3)
    arrow(ax,(0.32,0.832),(0.345,0.832))
    box(ax,0.80,0.67,0.185,0.235,'Host CPU path\nrestore valid hidden:\n(q-128)·s_out → RMS_unit\n→ 3×256 FWHT → γ_out\nverified P8-D decoder\nfrozen_basic / audited\ndynweight_basic (172/172 exact)',edge=GREEN,face='#EEF7F1',fs=6.3)
    arrow(ax,(0.55,0.832),(0.80,0.832))
    # lower reference row
    box(ax,0.175,0.52,0.175,0.16,'R_QDQ desktop reference\nfrozen W8A8 QDQ graph\nCPU ORT 1.32.0, ORT_DISABLE_ALL\n(not unquantized FP32)',edge=GREY,face='#F4F4F4',fs=6.5)
    box(ax,0.375,0.52,0.185,0.16,'Reference free-run\ny_ref = Decode(R_QDQ(x))\nno human transcript\nused for TF and M12',edge=GREY,face='#F4F4F4',fs=6.5)
    arrow(ax,(0.35,0.60),(0.375,0.60))
    box(ax,0.60,0.52,0.19,0.16,'Original adapted FP32\nparent (R_FP)\nhistorical-96 diagnostic only;\nno expanded FP32 inference',edge=ORANGE,face='#FFF3EC',fs=6.5)
    ax.text(0.01,0.64,'R_QDQ is the primary reference model.\nM12 pseudo-transcript baseline requires\na reference model, not human labels:\nall metrics are reference-transcript-free,\nnot reference-free.',ha='left',va='center',fontsize=6.2,color='#444444')
    box(ax,0.80,0.47,0.185,0.15,'Two endpoints\nnumerical (M1–M11)\nrecognition (WER/CER, failures)',edge=GREEN,face='#EEF7F1',fs=6.5)
    arrow(ax,(0.892,0.67),(0.892,0.62))
    # divider
    ax.plot([0.01,0.99],[0.435,0.435],color='#BBBBBB',lw=0.8,ls='--')
    ax.text(0.01,0.42,'B. Reference-transcript-free configuration selection on speaker-grouped held-out folds',fontsize=10,fontweight='bold',va='top')
    box(ax,0.012,0.20,0.155,0.18,'5 speaker-grouped folds\n99 metadata clusters\n2048 recordings split\n410/411/410/409/408\nclusters disjoint across folds',face='#E8F1FA',fs=6.7)
    box(ax,0.19,0.245,0.17,0.15,'Calibration pool\n= folds ≠ k\nsample B = 8,16,32,64,\n128,256,500 recordings\n(1000 paired draws; seed 52400)',face='#E8F1FA',fs=6.5)
    arrow(ax,(0.167,0.31),(0.19,0.31))
    box(ax,0.388,0.18,0.21,0.205,'Select candidate using ONLY\nunlabelled audio + reference model\nS0 Frozen  S1 random\nS2 M1 full MAE  S3 M2 valid MAE\nS4 M3 hidden rel-L2  S5 M6 TF-KL\nS6 M8 top-1 disagree  S7 M12 pseudo-WER\nS8 labelled calibration baseline',edge=PURPLE,face='#FBF3F8',fs=6.3,lw=1.2)
    arrow(ax,(0.36,0.31),(0.388,0.31))
    box(ax,0.626,0.25,0.155,0.145,'Persist selection record\n(metric values, selected\ncandidate, sample identity)\nBEFORE opening labels',edge=PURPLE,face='#FBF3F8',fs=6.5)
    arrow(ax,(0.598,0.31),(0.626,0.31))
    box(ax,0.808,0.16,0.18,0.225,'Held-out evaluation fold k\njoin human-reference WER/CER\nafter selection is fixed\nregret vs fold oracle S9\npairwise Δ vs S0 and S7\nspeaker-cluster uncertainty',edge=GREEN,face='#EEF7F1',fs=6.4)
    arrow(ax,(0.781,0.31),(0.808,0.31)); arrow(ax,(0.781,0.28),(0.808,0.22),ls='--')
    ax.text(0.50,0.065,'Authoritative physical outputs: 4 existing Phase 5.23 candidates reused after hash/contract checks; 8 new candidates compiled (QAIRT 2.52 / QNN 2.8.0) and newly executed.\nAll 12 candidates share graph structure, learned weights, rotation, decoder and recording cohort; only prespecified initializers change.',
            ha='center',va='center',fontsize=6.9,bbox=dict(boxstyle='round,pad=0.35',fc='#FAFAFA',ec='#CCCCCC',lw=0.7))
    save(fig,'figure1_study_design')

if __name__=='__main__':
    fig1()
    print('figure1 written')
