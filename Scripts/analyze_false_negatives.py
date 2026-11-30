"""
Analiza los falsos negativos por estudio en test_final.

Un falso negativo es un estudio etiquetado como patologico cuya
probabilidad media es inferior al umbral seleccionado en val_internal.

Genera:
- CSV con los falsos negativos de la CNN.
- CSV con los falsos negativos de DenseNet-169.
- CSV con los falsos negativos comunes a ambos modelos.
- JSON con un resumen cuantitativo.
- CSV con todas las predicciones por estudio y su clasificacion.
"""

import argparse
import json
from pathlib import Path

import pandas as pd


def load_and_aggregate(path, probability_column=None):
    data = pd.read_csv(path)

    if probability_column is None:
        if "prob" in data.columns:
            probability_column = "prob"
        elif "predicted_probability" in data.columns:
            probability_column = "predicted_probability"
        else:
            raise ValueError(f"No se encontro la columna de probabilidad en {path}")

    study = (
        data.groupby("study_key", as_index=False)
        .agg(
            true_label=("label", "first"),
            mean_probability=(probability_column, "mean"),
            n_images=("study_key", "size"),
        )
    )

    return study


def add_classification(study, threshold, model_name):
    study[f"{model_name}_probability"] = study["mean_probability"]
    study[f"{model_name}_prediction"] = (
        study["mean_probability"] >= threshold
    ).astype(int)
    study[f"{model_name}_false_negative"] = (
        (study["true_label"] == 1) & (study[f"{model_name}_prediction"] == 0)
    ).astype(int)

    return study


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cnn-predictions", required=True)
    parser.add_argument("--densenet-predictions", required=True)
    parser.add_argument("--cnn-threshold", type=float, required=True)
    parser.add_argument("--densenet-threshold", type=float, required=True)
    parser.add_argument("--output-prefix", required=True)
    parser.add_argument("--metadata", default=None)
    args = parser.parse_args()

    cnn = load_and_aggregate(args.cnn_predictions)
    densenet = load_and_aggregate(args.densenet_predictions)

    cnn = add_classification(cnn, args.cnn_threshold, "cnn")
    densenet = add_classification(densenet, args.densenet_threshold, "densenet")

    merged = cnn[
        [
            "study_key",
            "true_label",
            "cnn_probability",
            "cnn_prediction",
            "cnn_false_negative",
            "n_images",
        ]
    ].merge(
        densenet[
            [
                "study_key",
                "densenet_probability",
                "densenet_prediction",
                "densenet_false_negative",
            ]
        ],
        on="study_key",
        how="inner",
    )

    if args.metadata:
        metadata = pd.read_csv(args.metadata)

        key_column = None
        for candidate in ["study_key", "study_id", "StudyKey", "study"]:
            if candidate in metadata.columns:
                key_column = candidate
                break

        if key_column is None:
            raise ValueError(
                "No se encontro una columna de identificacion de estudio en el metadata"
            )

        metadata = metadata.rename(columns={key_column: "study_key"})
        metadata = metadata.drop_duplicates(subset="study_key")
        merged = merged.merge(metadata, on="study_key", how="left")

    merged["false_negative_either"] = (
        (merged["cnn_false_negative"] == 1)
        | (merged["densenet_false_negative"] == 1)
    ).astype(int)

    merged["false_negative_both"] = (
        (merged["cnn_false_negative"] == 1)
        & (merged["densenet_false_negative"] == 1)
    ).astype(int)

    output_prefix = Path(args.output_prefix)
    output_prefix.parent.mkdir(parents=True, exist_ok=True)

    all_predictions_path = output_prefix.with_suffix(".all_study_predictions.csv")
    merged.to_csv(all_predictions_path, index=False)

    cnn_fn = merged[merged["cnn_false_negative"] == 1].copy()
    densenet_fn = merged[merged["densenet_false_negative"] == 1].copy()
    common_fn = merged[merged["false_negative_both"] == 1].copy()

    cnn_fn_path = output_prefix.with_suffix(".cnn_false_negatives.csv")
    densenet_fn_path = output_prefix.with_suffix(".densenet169_false_negatives.csv")
    common_fn_path = output_prefix.with_suffix(".common_false_negatives.csv")

    cnn_fn.to_csv(cnn_fn_path, index=False)
    densenet_fn.to_csv(densenet_fn_path, index=False)
    common_fn.to_csv(common_fn_path, index=False)

    summary = {
        "partition": "test_final",
        "aggregation": "mean",
        "cnn_threshold": float(args.cnn_threshold),
        "densenet_threshold": float(args.densenet_threshold),
        "threshold_source": "val_internal",
        "n_studies": int(len(merged)),
        "n_pathological_studies": int((merged["true_label"] == 1).sum()),
        "cnn": {
            "false_negatives": int(merged["cnn_false_negative"].sum()),
            "false_negative_rate": float(
                merged["cnn_false_negative"].sum()
                / (merged["true_label"] == 1).sum()
            ),
            "mean_probability_false_negatives": float(
                cnn_fn["cnn_probability"].mean()
            ),
            "csv": str(cnn_fn_path),
        },
        "densenet169": {
            "false_negatives": int(merged["densenet_false_negative"].sum()),
            "false_negative_rate": float(
                merged["densenet_false_negative"].sum()
                / (merged["true_label"] == 1).sum()
            ),
            "mean_probability_false_negatives": float(
                densenet_fn["densenet_probability"].mean()
            ),
            "csv": str(densenet_fn_path),
        },
        "overlap": {
            "false_negatives_either_model": int(merged["false_negative_either"].sum()),
            "false_negatives_both_models": int(merged["false_negative_both"].sum()),
            "common_false_negative_rate": float(
                merged["false_negative_both"].sum()
                / (merged["true_label"] == 1).sum()
            ),
            "csv": str(common_fn_path),
        },
        "all_predictions": str(all_predictions_path),
    }

    if "region" in merged.columns:
        summary["false_negatives_by_region"] = {
            "cnn": cnn_fn["region"].value_counts(dropna=False).to_dict(),
            "densenet169": densenet_fn["region"].value_counts(dropna=False).to_dict(),
            "common": common_fn["region"].value_counts(dropna=False).to_dict(),
        }

    summary_path = output_prefix.with_suffix(".false_negatives_summary.json")
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()