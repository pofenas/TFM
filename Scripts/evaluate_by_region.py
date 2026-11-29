"""
Calcula metricas de discriminacion globales y por region anatomica,
agregando las probabilidades de cada estudio mediante la media.

No calcula metricas dependientes de un umbral de decision.
"""

import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score


def compute_metrics(y_true, y_score):
    return {
        "n_studies": int(len(y_true)),
        "prevalence": float(y_true.mean()),
        "auroc_study_mean": float(roc_auc_score(y_true, y_score)),
        "auprc_study_mean": float(average_precision_score(y_true, y_score)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    data = pd.read_csv(args.predictions)

    if "prob" in data.columns:
        probability_column = "prob"
    elif "predicted_probability" in data.columns:
        probability_column = "predicted_probability"
    else:
        raise ValueError("No se encontro la columna de probabilidad")

    required = {"study_key", "region", "label", probability_column}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Faltan columnas: {sorted(missing)}")

    study = (
        data.groupby(["study_key", "region"], as_index=False)
        .agg(
            true_label=("label", "first"),
            mean_probability=(probability_column, "mean"),
        )
    )

    y_true = study["true_label"].astype(int)
    y_score = study["mean_probability"].astype(float)

    result = {
        "aggregation": "mean",
        "n_images": int(len(data)),
        "n_studies": int(len(study)),
        "global": compute_metrics(y_true, y_score),
        "by_region": {},
    }

    for region, group in study.groupby("region"):
        result["by_region"][region] = compute_metrics(
            group["true_label"].astype(int),
            group["mean_probability"].astype(float),
        )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()