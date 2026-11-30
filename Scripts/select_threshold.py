"""
Selecciona el umbral de decision en val_internal.

La probabilidad de cada estudio se obtiene como la media de las
probabilidades de sus imagenes. El criterio es elegir, entre los
umbrales con sensibilidad igual o superior a 0.95, aquel con mayor
especificidad. En caso de empate, se prefiere mayor sensibilidad y,
despues, el umbral mas alto.

No utiliza test_final.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def compute_metrics(y_true, y_score, threshold):
    predicted = (y_score >= threshold).astype(int)

    tp = int(((predicted == 1) & (y_true == 1)).sum())
    tn = int(((predicted == 0) & (y_true == 0)).sum())
    fp = int(((predicted == 1) & (y_true == 0)).sum())
    fn = int(((predicted == 0) & (y_true == 1)).sum())

    sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    ppv = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    npv = tn / (tn + fn) if (tn + fn) > 0 else 0.0

    return {
        "threshold": float(threshold),
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "sensitivity": sensitivity,
        "specificity": specificity,
        "ppv": ppv,
        "npv": npv,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--output-prefix", required=True)
    parser.add_argument("--min-sensitivity", type=float, default=0.95)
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

    thresholds = np.linspace(0.0, 1.0, 1001)
    rows = [compute_metrics(y_true, y_score, t) for t in thresholds]
    metrics = pd.DataFrame(rows)

    eligible = metrics[metrics["sensitivity"] >= args.min_sensitivity]

    if eligible.empty:
        raise RuntimeError(
            f"Ningun umbral alcanza una sensibilidad de {args.min_sensitivity}"
        )

    selected = eligible.sort_values(
        ["specificity", "sensitivity", "threshold"],
        ascending=[False, False, False],
    ).iloc[0]

    output_prefix = Path(args.output_prefix)
    output_prefix.parent.mkdir(parents=True, exist_ok=True)

    table_path = output_prefix.with_suffix(".thresholds.csv")
    metrics.to_csv(table_path, index=False)

    summary = {
        "aggregation": "mean",
        "partition": "val_internal",
        "n_images": int(len(data)),
        "n_studies": int(len(study)),
        "prevalence_studies": float(y_true.mean()),
        "min_sensitivity": float(args.min_sensitivity),
        "selected_threshold": float(selected["threshold"]),
        "selected_metrics": {
            "sensitivity": float(selected["sensitivity"]),
            "specificity": float(selected["specificity"]),
            "ppv": float(selected["ppv"]),
            "npv": float(selected["npv"]),
            "tp": int(selected["tp"]),
            "tn": int(selected["tn"]),
            "fp": int(selected["fp"]),
            "fn": int(selected["fn"]),
        },
        "threshold_table": str(table_path),
    }

    summary_path = output_prefix.with_suffix(".selected_threshold.json")
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()