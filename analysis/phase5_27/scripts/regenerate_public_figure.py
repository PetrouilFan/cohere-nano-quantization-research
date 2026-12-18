#!/usr/bin/env python3
"""Regenerate public Figure 3 from public-safe Phase 5.27 figure data."""
from pathlib import Path
import argparse, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', required=True)
    a = ap.parse_args()
    root = Path(__file__).resolve().parents[3]
    res = root / 'results/phase5_27/figure_data'
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    cost = list(csv.DictReader((res / 'figure3_cost_vs_selection.csv').open()))
    budget = list(csv.DictReader((res / 'figure3_calibration_budget.csv').open()))
    fig, axes = plt.subplots(1, 2, figsize=(7.35, 3.25), gridspec_kw={'width_ratios': [1.12, 1]})
    ax = axes[0]
    ax.set_xscale('symlog', linthresh=1, linscale=1.0)
    ax.set_xlim(-0.2, 150)
    ax.axvspan(60, 75, color='#EDE9FE', alpha=0.55, lw=0, zorder=0)
    colors = {'S0': '#718096', 'S1': '#718096', 'S2': '#2B6CB0', 'S3': '#2B6CB0', 'S4': '#2B6CB0',
              'S5': '#1A365D', 'S6': '#1A365D', 'S7': '#1A365D', 'S8': '#C05621', 'F1': '#6B46C1'}
    for r in cost:
        m = r['method_code']
        ax.plot(float(r['measured_metric_analysis_wall_per_recording_s']), float(r['mean_wer_at_B128']),
                'o', ms=5.6, color=colors[m], markeredgecolor='white', markeredgewidth=0.5, zorder=4)
        ax.annotate(m, (float(r['measured_metric_analysis_wall_per_recording_s']), float(r['mean_wer_at_B128'])),
                    xytext=(5, 4), textcoords='offset points', fontsize=6.5, color=colors[m], fontweight='bold')
    ax.axhline(5.4920, color='0.55', ls=':', lw=1.0)
    ax.axhline(5.6100, color='0.55', ls='--', lw=1.0)
    ax.set_xticks([0, 2.35, 10, 65]); ax.set_xticklabels(['0', '2.35', '10', '65'])
    ax.set_xlabel('Measured desktop metric-analysis cost (s/recording; symlog scale)')
    ax.set_ylabel('Selected WER at B=128 (%)')
    ax.set_ylim(5.43, 6.25)
    ax.grid(axis='y', color='#E2E8F0', lw=0.6); ax.set_axisbelow(True)
    ax.set_title('(a) Selection evidence versus measured cost', loc='left')
    ax = axes[1]
    for m, ls, col in [('S1', '--', '#2B6CB0'), ('S4', '-', '#2B6CB0'), ('S5', '-', '#1A365D'),
                       ('S7', '-.', '#718096'), ('S8', '-', '#C05621'), ('F1', ':', '#6B46C1')]:
        pts = sorted((int(r['budget_recordings']), float(r['prob_within_0_25pp_of_empirical_best']))
                     for r in budget if r['method'] == m)
        if pts:
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker='o', ms=3.2, lw=1.4, ls=ls, color=col, label=m)
    ax.set_xscale('log', base=2)
    ax.set_xticks([8, 16, 32, 64, 128, 256, 500]); ax.set_xticklabels(['8', '16', '32', '64', '128', '256', '500'])
    ax.set_ylim(0, 0.82); ax.set_xlabel('Calibration recordings B')
    ax.set_ylabel('P(selected WER ≤ best + 0.25 pp)')
    ax.set_title('(b) Calibration budget and selection tolerance', loc='left')
    ax.grid(axis='y', color='#E2E8F0', lw=0.6); ax.set_axisbelow(True)
    ax.legend(frameon=False, loc='upper left', ncol=2, fontsize=5.9)
    fig.tight_layout(w_pad=1.4)
    for ext in ['pdf', 'png', 'svg']:
        fig.savefig(out / f'figure3_selection_cost_budget.{ext}', format=ext)
    plt.close(fig)
    print('public figure 3 written', sorted(p.name for p in out.glob('figure3_selection_cost_budget.*')))


if __name__ == '__main__':
    main()
