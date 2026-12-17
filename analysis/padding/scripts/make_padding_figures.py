#!/usr/bin/env python3
"""Generate publication figures for the padding-aware audit from public-safe data only.

Reads the previously published sanitized per-recording table (no speaker-cluster labels),
the sanitized aggregate result files in `analysis/padding/results/`, and the aggregate
statistical validation record. Writes vector PDF, SVG and 300-dpi PNG figures.
No private artifacts, raw audio, transcripts, tensors or weights are required.
"""
import argparse, json, datetime
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

REPO = Path(__file__).resolve().parents[3]
PKG = REPO / "analysis" / "padding"
DATA = REPO / "analysis" / "data" / "per_recording_derived_metrics_sanitized.csv"
RES = PKG / "results"
ap = argparse.ArgumentParser()
ap.add_argument("--out-dir", default=str(PKG / "figures"))
args = ap.parse_args()
OUT = Path(args.out_dir); OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA)
df["padded_tail_frames"] = 438 - df["valid_frames"]
df["frozen_full_mae"] = df["frozen_mae"]
df["delta_valid_mae_g4_minus_frozen"] = df["g4_valid_mae"] - df["frozen_valid_mae"]
agg = pd.read_csv(RES / "metric_aggregates.csv")
decomp = json.loads((RES / "padding_decomposition.json").read_text())
stats = json.loads((RES / "recognition_statistical_validation.json").read_text())

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "figure.titlesize": 10, "axes.linewidth": 0.7, "grid.linewidth": 0.4,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "svg.hashsalt": "cohere-nano-phase5.22-figures",
    "savefig.dpi": 300, "figure.dpi": 120,
})
META_PDF = {"Creator": "Cohere Nano padding-aware audit (public-safe figures)",
            "Producer": "Matplotlib", "CreationDate": datetime.datetime(2026, 12, 17, 0, 0, 0)}
META_SVG = {"Creator": "Cohere Nano padding-aware audit (public-safe figures)",
            "Date": "2026-12-17"}
COL = {"frozen": "#4C72B0", "g2": "#DD8452", "g4": "#55A868", "padded": "#B8B8B8", "valid": "#2B6CB0"}
DATASET_LABEL = {"CommonVoice17/el": "CommonVoice (el)", "FLEURS/el_gr": "FLEURS (el_gr)",
                 "STOMA": "STOMA", "LibriSpeech/train-clean-100": "LibriSpeech (en)"}
DS_COL = {"CommonVoice17/el": "#4C72B0", "FLEURS/el_gr": "#55A868", "STOMA": "#DD8452",
          "LibriSpeech/train-clean-100": "#8172B3"}

def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", metadata=META_PDF)
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight", metadata=META_SVG)
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", dpi=300)
    plt.close(fig)

# ---------- Fig 1: schematic of tensor regions ----------
fig, ax = plt.subplots(figsize=(7.1, 2.55))
ax.set_xlim(0, 438); ax.set_ylim(0, 11); ax.axis("off")
mean_valid = 438 * (1 - df.padding_fraction.mean())
ax.text(0, 10.55, "Tensor regions in the serialized encoder evaluation", fontsize=9.5, fontweight="bold", va="top")
ax.add_patch(Rectangle((0, 6.0), mean_valid, 1.55, facecolor="#2B6CB0", edgecolor="black", lw=0.8))
ax.add_patch(Rectangle((mean_valid, 6.0), 438 - mean_valid, 1.55, facecolor="#D9D9D9", edgecolor="black", lw=0.8, hatch="///"))
ax.text(mean_valid / 2, 6.78, "valid", ha="center", va="center", color="white", fontsize=8, fontweight="bold")
ax.text(mean_valid + (438 - mean_valid) / 2, 6.78, "padded tail (computed activations)", ha="center", va="center", color="#222222", fontsize=8)
ax.plot([mean_valid, mean_valid], [5.7, 7.7], color="black", lw=1.0, ls="--")
ax.text(438, 8.25, "438 x 768 tensor (fixed capacity ~35.0 s; hop 160, subsampling 8)", ha="right", va="bottom", fontsize=7.8)
ax.annotate("", xy=(0, 5.1), xytext=(mean_valid, 5.1), arrowprops=dict(arrowstyle="<->", lw=1.0))
ax.text(mean_valid / 2, 4.45, "mean 94.9 / 438 frames (21.7%)\nonly these enter the decoder", ha="center", va="top", fontsize=7.6)
ax.annotate("", xy=(mean_valid, 5.1), xytext=(438, 5.1), arrowprops=dict(arrowstyle="<->", lw=1.0))
ax.text((mean_valid + 438) / 2, 4.45, "mean 343.1 / 438 positions (78.3%)\ncomputed tail frames, excluded before decoding", ha="center", va="top", fontsize=7.6)
ax.text(0, 1.15, "Region identity: valid_frames = floor((feature_frames - 1) / 8) + 1, clipped to <= 438. Per-recording identities satisfied to < 2e-15.", fontsize=7.6, va="center")
ax.text(0, 0.35, "All reported values are recording-equal means over 96 recordings; raw codes lie on 0..255 and restored hidden states use the fixed output scale.", fontsize=7.6, va="center", color="#333333")
save(fig, "fig1_tensor_regions")

# ---------- Fig 2: padding distribution ----------
fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.8), gridspec_kw={"width_ratios": [1.15, 1]})
ax = axes[0]
bins = np.linspace(0.30, 1.0, 22)
bottom = np.zeros(len(bins) - 1)
for ds in ["CommonVoice17/el", "STOMA", "FLEURS/el_gr", "LibriSpeech/train-clean-100"]:
    vals = df.loc[df["set"] == ds, "padding_fraction"].values
    h, _ = np.histogram(vals, bins=bins)
    ax.bar(bins[:-1], h, width=np.diff(bins), bottom=bottom, align="edge",
           color=DS_COL[ds], edgecolor="white", linewidth=0.4, label=DATASET_LABEL[ds])
    bottom += h
ax.axvline(df.padding_fraction.mean(), color="black", ls="--", lw=1)
ax.set_ylim(0, 27)
ax.text(df.padding_fraction.mean() + 0.012, 25.8, f"mean {df.padding_fraction.mean():.3f}", ha="left", va="top", fontsize=7.6)
ax.set_xlabel("Padding fraction of the 438-frame encoder tensor")
ax.set_ylabel("Recordings (stacked by dataset, n = 96)")
ax.set_title("(a) Padding distribution", loc="left", fontweight="bold")
ax.legend(frameon=False, loc="upper left", fontsize=6.8, handlelength=1.2, labelspacing=0.25)
ax.grid(axis="y", alpha=0.25)
ax = axes[1]
for ds in ["CommonVoice17/el", "STOMA", "FLEURS/el_gr", "LibriSpeech/train-clean-100"]:
    s = df[df["set"] == ds]
    ax.scatter(s.duration_s, s.padding_fraction, s=18, alpha=0.85, color=DS_COL[ds], edgecolor="white", linewidth=0.3, label=DATASET_LABEL[ds])
ax.set_xscale("log")
ax.set_xticks([2, 3, 4, 5, 6, 8, 10, 15, 20])
ax.set_xticklabels(["2", "3", "4", "5", "6", "8", "10", "15", "20"])
ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.set_xlabel("Audio duration (s, log scale)")
ax.set_ylabel("Padding fraction")
ax.set_title("(b) Padding vs. duration", loc="left", fontweight="bold")
ax.grid(alpha=0.25)
fig.tight_layout()
save(fig, "fig2_padding_distribution")

# ---------- Fig 3: full / valid / padded MAE ----------
fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.85), gridspec_kw={"width_ratios": [1.35, 1]})
ax = axes[0]
regions = ["full", "valid", "padded"]
x = np.arange(len(regions)); w = 0.25
for i, (sysname, label) in enumerate([("frozen", "Frozen H5"), ("g2", "G2"), ("g4", "G4")]):
    vals = [agg[(agg.system == sysname) & (agg.subset == r) & (agg.metric == "mae")].recording_mean.iloc[0] for r in regions]
    bars = ax.bar(x + (i - 1) * w, vals, width=w, color=COL[sysname], label=label, edgecolor="white", linewidth=0.5)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.15, f"{v:.2f}", ha="center", va="bottom", fontsize=6.8, rotation=90)
ax.set_xticks(x); ax.set_xticklabels(["Full tensor", "Valid frames", "Padded tail"])
ax.set_ylabel("Recording-mean code MAE")
ax.set_ylim(0, 9.9)
ax.set_title("(a) Error depends strongly on region", loc="left", fontweight="bold")
ax.legend(frameon=False, ncol=3, loc="upper right")
ax.grid(axis="y", alpha=0.25)
ax = axes[1]
x2 = np.arange(len(regions)); w2 = 0.25
for i, (sysname, label) in enumerate([("frozen", "Frozen H5"), ("g2", "G2"), ("g4", "G4")]):
    vals = [agg[(agg.system == sysname) & (agg.subset == r) & (agg.metric == "hidden_rel_l2")].recording_mean.iloc[0] for r in regions]
    bars = ax.bar(x2 + (i - 1) * w2, vals, width=w2, color=COL[sysname], label=label, edgecolor="white", linewidth=0.5)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", va="bottom", fontsize=7.0, rotation=90)
ax.set_xticks(x2); ax.set_xticklabels(["Full", "Valid", "Padded"])
ax.set_ylabel("Recording-mean hidden rel-L2")
ax.set_ylim(0, 1.18)
ax.set_title("(b) Restored hidden rel-L2", loc="left", fontweight="bold")
ax.grid(axis="y", alpha=0.25)
fig.subplots_adjust(left=0.085, right=0.985, bottom=0.17, top=0.86, wspace=0.34)
save(fig, "fig3_region_error")

# ---------- Fig 4: decomposition ----------
fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.75), gridspec_kw={"width_ratios": [1.15, 1]})
ax = axes[0]
# exact values from decomposition structure: compute directly
def mae(sysn, reg):
    return df[f"{sysn}_{reg}_mae"].mean()
pairs = [("Frozen -> G2", "frozen", "g2"), ("Frozen -> G4", "frozen", "g4"), ("G2 -> G4", "g2", "g4")]
labels = [p[0] for p in pairs]
valid_contrib = []
pad_contrib = []
for _, a, b in pairs:
    cv = ((df["valid_frames"] / 438.0) * (df[f"{a}_valid_mae"] - df[f"{b}_valid_mae"])).mean()
    cp = ((df["padded_tail_frames"] / 438.0) * (df[f"{a}_padded_mae"] - df[f"{b}_padded_mae"])).mean()
    valid_contrib.append(cv); pad_contrib.append(cp)
x = np.arange(len(pairs)); w = 0.32
ax.bar(x - w / 2, pad_contrib, width=w, color="#C44E52", label="Padded contribution", edgecolor="white")
ax.bar(x + w / 2, valid_contrib, width=w, color="#4C72B0", label="Valid contribution", edgecolor="white")
for i in range(len(pairs)):
    ax.text(x[i] - w / 2, pad_contrib[i] + (0.025 if pad_contrib[i] >= 0 else -0.055), f"{pad_contrib[i]:+.3f}", ha="center", fontsize=7.5)
    ax.text(x[i] + w / 2, valid_contrib[i] + (0.025 if valid_contrib[i] >= 0 else -0.055), f"{valid_contrib[i]:+.3f}", ha="center", fontsize=7.5)
ax.axhline(0, color="black", lw=0.7)
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel("Contribution to full-tensor MAE reduction (codes)")
ax.set_ylim(-0.28, 1.42)
ax.set_title("(a) Full-tensor reduction decomposed", loc="left", fontweight="bold")
ax.legend(frameon=False, loc="upper left", fontsize=6.8, handlelength=1.2, labelspacing=0.25)
ax.grid(axis="y", alpha=0.25)
ax = axes[1]
weight_labels = ["Rec/pos/\ndataset", "Speaker\ncluster", "Language", "Duration", "Leave-one\ncluster"]
weight_vals = []
# derive weighted shares from decomp keys if available else known values from analysis
def find_share(d, names):
    # recursive search for dict with weighted_padded_share etc
    pass
# hard-code verified values read from JSON when discoverable
dec6 = decomp["decomposition"]
shares = [
    100.0 * dec6["primary_pair"]["padded_share_of_total"],
    100.0 * dec6["by_weighting_mae_frozen_g4"]["speaker_equal"]["padded_share_of_total"],
    100.0 * dec6["by_weighting_mae_frozen_g4"]["language_equal"]["padded_share_of_total"],
    100.0 * dec6["by_weighting_mae_frozen_g4"]["duration_weighted_feature_frames"]["padded_share_of_total"],
]
ax.bar(np.arange(4), shares, color=["#55A868", "#4C72B0", "#DD8452", "#8172B3"], edgecolor="white")
for i, v in enumerate(shares):
    ax.text(i, v + 1.0, f"{v:.2f}%", ha="center", fontsize=7.5)
lo, hi = [100.0 * x for x in dec6["leave_one_out"]["leave_one_speaker_cluster_out"]["padded_share_range"]]
ax.plot([4, 4], [lo, hi], color="black", lw=3, solid_capstyle="round")
ax.plot([4], [(lo + hi) / 2], marker="o", color="black", ms=5)
ax.text(4, hi + 3.0, f"{lo:.1f}-{hi:.1f}%", ha="center", fontsize=6.2)
ax.set_xticks(range(5)); ax.set_xticklabels(weight_labels, fontsize=7.0)
ax.set_xlim(-0.55, 4.65)
ax.set_ylabel("Padded share of full-tensor MAE reduction (%)")
ax.set_ylim(0, 122)
ax.set_title("(b) Robustness of padded share", loc="left", fontweight="bold")
ax.grid(axis="y", alpha=0.25)
fig.subplots_adjust(left=0.09, right=0.985, bottom=0.22, top=0.85, wspace=0.36)
save(fig, "fig4_decomposition")

# ---------- Fig 5: paired changes ----------
fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.85))
ax = axes[0]
rng = np.random.default_rng(521)
y = df.delta_wer_g4_minus_frozen_pp.values
xval = df.delta_valid_mae_g4_minus_frozen.values
xj = xval + rng.normal(0, 0.015, len(xval))
yj = y + rng.normal(0, 0.012, len(y))
for lang, col, lab in [("el", "#4C72B0", "Greek (n=72)"), ("en", "#DD8452", "English (n=24)")]:
    m = df.language.values == lang
    ax.scatter(xj[m], yj[m], s=17, alpha=0.78, color=col, edgecolor="white", linewidth=0.25, label=lab)
ax.axhline(0, color="black", lw=0.7); ax.axvline(0, color="black", lw=0.7)
ax.set_xlabel("Delta valid-frame MAE, G4 minus frozen (codes)")
ax.set_ylabel("Delta WER, G4 minus frozen (pp)")
ax.set_title("(a) Paired valid-error vs. WER change", loc="left", fontweight="bold")
ax.legend(frameon=False, loc="upper right", fontsize=7.5)
ax.grid(alpha=0.22)
ax.text(0.02, 0.03, "Spearman rho = -0.088 (p = 0.40); 9 lower / 77 tied / 10 higher WER",
        transform=ax.transAxes, fontsize=7.2)
ax = axes[1]
# scatter delta full vs delta valid, highlight recordings where full improves but valid worsens
xf = df.delta_mae_g4_minus_frozen.values
xv = df.delta_valid_mae_g4_minus_frozen.values
mask_cross = (xf < 0) & (xv > 0)
ax.scatter(xf[~mask_cross], xv[~mask_cross], s=17, alpha=0.7, color="#55A868", edgecolor="white", linewidth=0.25, label="Same direction / other")
ax.scatter(xf[mask_cross], xv[mask_cross], s=26, alpha=0.9, color="#C44E52", edgecolor="black", linewidth=0.35, label=f"Full improves, valid worsens (n={mask_cross.sum()})")
lim = [-5.5, 1.2]
ax.plot(lim, lim, ls=":", color="gray", lw=0.8)
ax.axhline(0, color="black", lw=0.7); ax.axvline(0, color="black", lw=0.7)
ax.set_xlim(lim); ax.set_ylim(-3.2, 2.1)
ax.set_xlabel("Delta full-tensor MAE (codes)")
ax.set_ylabel("Delta valid-frame MAE (codes)")
ax.set_title("(b) Aggregation sign reversal", loc="left", fontweight="bold")
ax.legend(frameon=True, framealpha=0.9, edgecolor="none", loc="lower right", fontsize=6.6)
ax.grid(alpha=0.22)
fig.subplots_adjust(left=0.085, right=0.985, bottom=0.19, top=0.88, wspace=0.28)
save(fig, "fig5_paired_changes")

# ---------- Fig 6: within-runtime scatter ----------
fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.75), sharey=True)
for ax, colname, title, rho, ci in [
    (axes[0], "frozen_full_mae", "(a) Full-tensor MAE vs. WER", "rho = -0.016, p = 0.87", "[-0.240, +0.245]"),
    (axes[1], "frozen_valid_mae", "(b) Valid-frame MAE vs. WER", "rho = +0.085, p = 0.41", "[-0.121, +0.267]")]:
    for lang, col, lab in [("el", "#4C72B0", "Greek"), ("en", "#DD8452", "English")]:
        s = df[df.language == lang]
        ax.scatter(s[colname], s.frozen_wer_pct + rng.normal(0, 0.06, len(s)), s=16, alpha=0.78, color=col, edgecolor="white", linewidth=0.25, label=lab)
    ax.set_xlabel("Frozen physical raw-code MAE (codes)")
    ax.set_title(title, loc="left", fontweight="bold")
    ax.grid(alpha=0.22)
    ax.text(0.03, 0.96, f"Spearman {rho}\ncluster 95% CI {ci}", transform=ax.transAxes, va="top", fontsize=7.6)
axes[0].set_ylabel("Frozen physical WER (%)")
axes[0].set_ylim(-1.5, 60)
axes[0].legend(frameon=False, loc="upper right", fontsize=7.5)
fig.subplots_adjust(left=0.085, right=0.99, bottom=0.18, top=0.88, wspace=0.10)
save(fig, "fig7_within_runtime")

# ---------- Fig 7: sensitivity forest + precision ----------
fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.1), gridspec_kw={"width_ratios": [1.25, 1]})
ax = axes[0]
sub = stats["subgroups"]
# inspect structure robustly
def get_entry(names):
    if isinstance(sub, dict):
        for n in names:
            if n in sub: return sub[n]
    return None
# Read subgroup estimates and canonical pooled interval from verified aggregate records.
canon = stats["bootstrap_canonical_2000"]["wer"]
sg = stats["subgroups"]
rows = [
    ("Pooled (n=96)", stats["paired_g4_vs_frozen"]["delta_wer_pp"], canon["ci95"][0], canon["ci95"][1]),
    ("Greek (n=72)", sg["language"]["el"]["delta_wer_pp"], *sg["language"]["el"]["ci95_pp"]),
    ("English (n=24)", sg["language"]["en"]["delta_wer_pp"], *sg["language"]["en"]["ci95_pp"]),
    ("B32 (n=32)", sg["split"]["B32"]["delta_wer_pp"], *sg["split"]["B32"]["ci95_pp"]),
    ("C64 (n=64)", sg["split"]["C64"]["delta_wer_pp"], *sg["split"]["C64"]["ci95_pp"]),
    ("Duration short (n=48)", sg["duration_median_split"]["short"]["delta_wer_pp"], *sg["duration_median_split"]["short"]["ci95_pp"]),
    ("Duration long (n=48)", sg["duration_median_split"]["long"]["delta_wer_pp"], *sg["duration_median_split"]["long"]["ci95_pp"]),
]
ys = np.arange(len(rows))[::-1]
for yv, (lab, est, lo, hi) in zip(ys, rows):
    c = "#333333" if lab.startswith("Pooled") else "#4C72B0"
    ax.plot([lo, hi], [yv, yv], color=c, lw=1.3)
    ax.plot(est, yv, "o", color=c, ms=4.5)
ax.axvline(0, color="gray", ls="--", lw=0.8)
ax.set_yticks(ys); ax.set_yticklabels([r[0] for r in rows], fontsize=7.5)
ax.set_xlabel("Delta WER, G4 minus frozen (pp), 95% CI")
ax.set_title("(a) Subgroup sensitivity", loc="left", fontweight="bold")
ax.set_xlim(-2.7, 2.7); ax.grid(axis="x", alpha=0.25)
ax = axes[1]
eff = np.linspace(0.05, 1.0, 100)
# power = Phi(|eff|/se - z_.975) + Phi(-|eff|/se - z_.975)
from math import erf, sqrt
def Phi(z): return 0.5 * (1 + erf(z / sqrt(2)))
se_rec = stats["precision"]["canonical_2000_stored_se"]["se_pp"]
se_cl = stats["precision"]["cluster_2000_stored_se"]["se_pp"]
pr = [Phi(e / se_rec - 1.959964) + Phi(-e / se_rec - 1.959964) for e in eff]
pc = [Phi(e / se_cl - 1.959964) + Phi(-e / se_cl - 1.959964) for e in eff]
ax.plot(eff, pr, color="#4C72B0", lw=1.5, label=f"Recording bootstrap SE {se_rec:.3f}")
ax.plot(eff, pc, color="#C44E52", lw=1.5, label=f"Cluster bootstrap SE {se_cl:.3f}")
ax.axhline(0.8, color="gray", ls="--", lw=0.8)
ax.axvline(0.5, color="gray", ls=":", lw=0.8)
ax.set_xlabel("True absolute WER change (pp)")
ax.set_ylabel("Approximate power at n = 96")
ax.set_title("(b) Precision limits", loc="left", fontweight="bold")
ax.set_ylim(0, 1.02); ax.grid(alpha=0.25)
ax.legend(frameon=False, loc="upper left", fontsize=7.0)
fig.tight_layout()
save(fig, "fig6_sensitivity_precision")

print("figures written:", sorted(p.name for p in OUT.glob("*")))
