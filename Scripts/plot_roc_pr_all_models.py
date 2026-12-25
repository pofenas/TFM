import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (average_precision_score, precision_recall_curve,
                             roc_auc_score, roc_curve)

MODELS = ["simple_cnn", "densenet169", "efficientnet_b0",
          "efficientnet_b3", "vit_b16", "swin_t"]
NAMES = {"simple_cnn": "CNN sencilla", "densenet169": "DenseNet-169",
         "efficientnet_b0": "EfficientNet-B0", "efficientnet_b3": "EfficientNet-B3",
         "vit_b16": "ViT-B/16", "swin_t": "Swin-T"}
R = Path("../Results")
P = R / "predictions"
OUT = R / "final" / "figures"
OUT.mkdir(parents=True, exist_ok=True)


def first_existing(paths):
    for p in paths:
        if p.exists():
            return p
    raise FileNotFoundError([str(p) for p in paths])


def load_test(m):
    f = first_existing([P / f"{m}_test_final.csv", P / f"test_final_{m}.csv"])
    d = pd.read_csv(f)
    col = "prob" if "prob" in d.columns else "predicted_probability"
    g = d.groupby("study_key").agg(label=("label", "first"), score=(col, "mean"))
    return g


def load_threshold(m):
    f = first_existing([R / "thresholds" / f"{m}.selected_threshold.json"])
    return json.loads(f.read_text())["selected_threshold"]


fig, (ax_roc, ax_pr) = plt.subplots(1, 2, figsize=(13, 6))
prevalence = None
for i, m in enumerate(MODELS):
    g = load_test(m)
    y, s = g["label"].to_numpy(int), g["score"].to_numpy()
    prevalence = y.mean()
    thr = load_threshold(m)
    pred = s >= thr
    sens = (pred & (y == 1)).sum() / (y == 1).sum()
    spec = (~pred & (y == 0)).sum() / (y == 0).sum()
    prec = (pred & (y == 1)).sum() / max(pred.sum(), 1)
    color = f"C{i}"
    fpr, tpr, _ = roc_curve(y, s)
    ax_roc.plot(fpr, tpr, color=color,
                label=f"{NAMES[m]} (AUROC {roc_auc_score(y, s):.3f})")
    ax_roc.plot(1 - spec, sens, "o", color=color, markeredgecolor="k")
    pr, rc, _ = precision_recall_curve(y, s)
    ax_pr.plot(rc, pr, color=color,
               label=f"{NAMES[m]} (AUPRC {average_precision_score(y, s):.3f})")
    ax_pr.plot(sens, prec, "o", color=color, markeredgecolor="k")

ax_roc.plot([0, 1], [0, 1], "k--", lw=1)
ax_roc.set(xlabel="1 - especificidad", ylabel="Sensibilidad", title="Curva ROC")
ax_pr.axhline(prevalence, color="k", ls="--", lw=1)
ax_pr.set(xlabel="Sensibilidad (recall)", ylabel="Precisión", title="Curva precisión-recall")
for ax in (ax_roc, ax_pr):
    ax.legend(loc="lower right" if ax is ax_roc else "lower left", fontsize=9)
    ax.grid(alpha=0.3)
fig.suptitle("test_final por estudio. Los círculos marcan el umbral seleccionado en val_internal")
fig.tight_layout()
fig.savefig(OUT / "fig_roc_pr_test_final_all_models.png", dpi=200)
print("Guardado:", OUT / "fig_roc_pr_test_final_all_models.png")