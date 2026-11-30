"""
Genera curvas ROC y precision-recall por estudio.

La probabilidad de cada estudio se obtiene como la media de las
probabilidades de sus imagenes. No calcula ni modifica umbrales.
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import roc_curve, precision_recall_curve, roc_auc_score, average_precision_score


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--title", required=True)
    args = parser.parse_args()

    data = pd.read_csv(args.predictions)

    if "prob" in data.columns:
        probability_column = "prob"
    elif "predicted_probability" in data.columns:
        probability_column = "predicted_probability"
    else:
        raise ValueError("No se encontro la columna de probabilidad")

    study = (
        data.groupby("study_key", as_index=False)
        .agg(
            true_label=("label", "first"),
            mean_probability=(probability_column, "mean"),
        )
    )

    y_true = study["true_label"].astype(int)
    y_score = study["mean_probability"].astype(float)

    fpr, tpr, _ = roc_curve(y_true, y_score)
    precision, recall, _ = precision_recall_curve(y_true, y_score)

    auroc = roc_auc_score(y_true, y_score)
    auprc = average_precision_score(y_true, y_score)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    axes[0].plot(fpr, tpr, linewidth=2)
    axes[0].plot([0, 1], [0, 1], linestyle="--", linewidth=1, color="grey")
    axes[0].set_xlabel("Tasa de falsos positivos")
    axes[0].set_ylabel("Sensibilidad")
    axes[0].set_title(f"Curva ROC por estudio\nAUROC = {auroc:.3f}")
    axes[0].set_xlim(0, 1)
    axes[0].set_ylim(0, 1.02)
    axes[0].grid(alpha=0.3)

    axes[1].plot(recall, precision, linewidth=2)
    axes[1].set_xlabel("Sensibilidad")
    axes[1].set_ylabel("Precision")
    axes[1].set_title(f"Curva precision-recall por estudio\nAUPRC = {auprc:.3f}")
    axes[1].set_xlim(0, 1)
    axes[1].set_ylim(0, 1.02)
    axes[1].grid(alpha=0.3)

    fig.suptitle(args.title)
    fig.tight_layout()

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)

    metrics = {
        "aggregation": "mean",
        "n_images": int(len(data)),
        "n_studies": int(len(study)),
        "auroc_study_mean": float(auroc),
        "auprc_study_mean": float(auprc),
        "figure": str(output),
    }

    metrics_path = output.with_suffix(".metrics.json")
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()