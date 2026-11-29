"""
Calcula metricas por estudio en val_internal usando el maximo
de las probabilidades de las imagenes de cada estudio.
"""

import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    data = pd.read_csv(args.predictions)

    required = {"study_key", "label", "prob"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Faltan columnas: {sorted(missing)}")

    study = (
        data.groupby("study_key", as_index=False)
        .agg(
            true_label=("label", "first"),
            max_probability=("prob", "max"),
        )
    )

    y_true = study["true_label"].astype(int)
    y_score = study["max_probability"].astype(float)

    result = {
        "aggregation": "max",
        "n_images": int(len(data)),
        "n_studies": int(len(study)),
        "prevalence_images": float(data["label"].astype(int).mean()),
        "prevalence_studies": float(y_true.mean()),
        "auroc_study_max": float(roc_auc_score(y_true, y_score)),
        "auprc_study_max": float(average_precision_score(y_true, y_score)),
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()