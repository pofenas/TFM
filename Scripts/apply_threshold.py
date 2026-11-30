"""
Aplica un umbral seleccionado en val_internal a test_final.

La probabilidad de cada estudio se obtiene como la media de las
probabilidades de sus imagenes. Calcula la matriz de confusion,
metricas derivadas y guarda una figura de la matriz.

No realiza ninguna seleccion ni ajuste adicional del umbral.
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--threshold", type=float, required=True)
    parser.add_argument("--output-prefix", required=True)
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

    y_true = study["true_label"].astype(int).to_numpy()
    y_score = study["mean_probability"].astype(float).to_numpy()
    y_pred = (y_score >= args.threshold).astype(int)

    tp = int(((y_pred == 1) & (y_true == 1)).sum())
    tn = int(((y_pred == 0) & (y_true == 0)).sum())
    fp = int(((y_pred == 1) & (y_true == 0)).sum())
    fn = int(((y_pred == 0) & (y_true == 1)).sum())

    sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    npv = tn / (tn + fn) if (tn + fn) > 0 else 0.0
    f1 = (
        2 * precision * sensitivity / (precision + sensitivity)
        if (precision + sensitivity) > 0
        else 0.0
    )
    balanced_accuracy = (sensitivity + specificity) / 2
    accuracy = (tp + tn) / (tp + tn + fp + fn)

    confusion = np.array([[tn, fp], [fn, tp]])

    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(confusion, cmap="Blues")

    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["Predicho normal", "Predicho patologico"])
    ax.set_yticklabels(["Real normal", "Real patologico"])
    ax.set_xlabel("Prediccion")
    ax.set_ylabel("Etiqueta real")
    ax.set_title(
        f"{args.title}\nUmbral = {args.threshold:.3f}"
    )

    for i in range(2):
        for j in range(2):
            ax.text(
                j,
                i,
                str(confusion[i, j]),
                ha="center",
                va="center",
                fontsize=16,
                color="black",
            )

    fig.colorbar(im, ax=ax)
    fig.tight_layout()

    output_prefix = Path(args.output_prefix)
    output_prefix.parent.mkdir(parents=True, exist_ok=True)

    figure_path = output_prefix.with_suffix(".confusion_matrix.png")
    fig.savefig(figure_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    result = {
        "partition": "test_final",
        "aggregation": "mean",
        "threshold": float(args.threshold),
        "threshold_source": "val_internal",
        "n_images": int(len(data)),
        "n_studies": int(len(study)),
        "prevalence_studies": float(y_true.mean()),
        "confusion_matrix": {
            "true_negative": tn,
            "false_positive": fp,
            "false_negative": fn,
            "true_positive": tp,
        },
        "metrics": {
            "sensitivity": sensitivity,
            "specificity": specificity,
            "precision": precision,
            "negative_predictive_value": npv,
            "f1": f1,
            "balanced_accuracy": balanced_accuracy,
            "accuracy": accuracy,
        },
        "figure": str(figure_path),
    }

    json_path = output_prefix.with_suffix(".test_final_metrics.json")
    json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    study.to_csv(
        output_prefix.with_suffix(".test_final_study_predictions.csv"),
        index=False,
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()