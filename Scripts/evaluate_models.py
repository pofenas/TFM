"""
Tarea 40: metricas por imagen y por estudio.

Calcula AUROC y AUPRC a nivel de imagen y de estudio.
No selecciona umbral, no calcula sensibilidad, especificidad ni VPN.
"""

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score


def find_column(columns, candidates):
    for candidate in candidates:
        for column in columns:
            if candidate.lower() in column.lower():
                return column
    raise ValueError(
        f"No se encontro una columna adecuada entre: {candidates}. "
        f"Columnas disponibles: {list(columns)}"
    )


def extract_study_id(image_path):
    match = re.search(r"(study\d+)", str(image_path))
    if match is None:
        raise ValueError(f"No se pudo identificar el estudio en: {image_path}")
    return match.group(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    data = pd.read_csv(args.predictions)

    probability_column = find_column(
        data.columns,
        ["predicted_probability", "probability", "prob"],
    )
    label_column = find_column(data.columns, ["label"])
    path_column = find_column(data.columns, ["image_path", "path"])

    data["study_id"] = data["study_key"]
    y_true = data[label_column].astype(int).to_numpy()
    y_score = data[probability_column].astype(float).to_numpy()

    study = (
        data.groupby("study_id", as_index=False)
        .agg(
            true_label=(label_column, "first"),
            predicted_probability=(probability_column, "mean"),
        )
    )

    metrics = {
        "n_images": int(len(data)),
        "n_studies": int(len(study)),
        "prevalence_images": float(y_true.mean()),
        "prevalence_studies": float(study["true_label"].mean()),
        "auroc_image": float(roc_auc_score(y_true, y_score)),
        "auprc_image": float(average_precision_score(y_true, y_score)),
        "auroc_study_mean": float(
            roc_auc_score(
                study["true_label"],
                study["predicted_probability"],
            )
        ),
        "auprc_study_mean": float(
            average_precision_score(
                study["true_label"],
                study["predicted_probability"],
            )
        ),
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2)

    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()