"""
Calcula intervalos de confianza bootstrap para AUROC y AUPRC por estudio.

La unidad de remuestreo es el estudio. Para cada iteracion se seleccionan
estudios con reemplazo y se recalculan AUROC y AUPRC. La probabilidad de
cada estudio es la media de las probabilidades de sus imagenes.

Genera un JSON con la estimacion puntual, el intervalo de confianza del
95% y los metadatos del analisis.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score


def aggregate_by_study(data, probability_column):
    study = (
        data.groupby("study_key", as_index=False)
        .agg(
            true_label=("label", "first"),
            mean_probability=(probability_column, "mean"),
        )
    )

    return (
        study["true_label"].astype(int).to_numpy(),
        study["mean_probability"].astype(float).to_numpy(),
    )


def bootstrap_metric(y_true, y_score, metric_function, n_bootstraps, seed):
    rng = np.random.default_rng(seed)
    n_studies = len(y_true)
    estimates = []

    for _ in range(n_bootstraps):
        indices = rng.integers(0, n_studies, size=n_studies)
        y_true_sample = y_true[indices]
        y_score_sample = y_score[indices]

        if len(np.unique(y_true_sample)) < 2:
            continue

        estimates.append(metric_function(y_true_sample, y_score_sample))

    estimates = np.asarray(estimates, dtype=float)
    point_estimate = metric_function(y_true, y_score)

    return {
        "point_estimate": float(point_estimate),
        "bootstrap_mean": float(estimates.mean()),
        "ci_95_lower": float(np.percentile(estimates, 2.5)),
        "ci_95_upper": float(np.percentile(estimates, 97.5)),
        "n_valid_bootstraps": int(len(estimates)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--partition", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--n-bootstraps", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    data = pd.read_csv(args.predictions)

    if "prob" in data.columns:
        probability_column = "prob"
    elif "predicted_probability" in data.columns:
        probability_column = "predicted_probability"
    else:
        raise ValueError("No se encontro la columna de probabilidad")

    y_true, y_score = aggregate_by_study(data, probability_column)

    if len(np.unique(y_true)) < 2:
        raise RuntimeError("La particion debe contener ambas clases")

    auc_roc = bootstrap_metric(
        y_true,
        y_score,
        roc_auc_score,
        args.n_bootstraps,
        args.seed,
    )

    auc_pr = bootstrap_metric(
        y_true,
        y_score,
        average_precision_score,
        args.n_bootstraps,
        args.seed + 1,
    )

    result = {
        "model": args.model,
        "partition": args.partition,
        "aggregation": "mean",
        "n_images": int(len(data)),
        "n_studies": int(len(y_true)),
        "n_positive_studies": int(y_true.sum()),
        "n_negative_studies": int(len(y_true) - y_true.sum()),
        "prevalence_studies": float(y_true.mean()),
        "n_bootstraps_requested": int(args.n_bootstraps),
        "seed": int(args.seed),
        "auc_roc": auc_roc,
        "auc_pr": auc_pr,
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()