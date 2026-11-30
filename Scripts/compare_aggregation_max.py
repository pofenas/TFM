"""
Compara la agregacion por media y por maximo en val_internal.

No modifica los resultados primarios ni utiliza test_final.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score


def aggregate(data, probability_column, method):
    if method == "mean":
        study = data.groupby("study_key", as_index=False).agg(
            true_label=("label", "first"),
            score=(probability_column, "mean"),
        )
    elif method == "max":
        study = data.groupby("study_key", as_index=False).agg(
            true_label=("label", "first"),
            score=(probability_column, "max"),
        )
    else:
        raise ValueError("Metodo no valido")

    return (
        study["true_label"].astype(int).to_numpy(),
        study["score"].astype(float).to_numpy(),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    data = pd.read_csv(args.predictions)
    probability_column = (
        "prob" if "prob" in data.columns else "predicted_probability"
    )

    results = {}

    for method in ["mean", "max"]:
        y_true, y_score = aggregate(data, probability_column, method)
        results[method] = {
            "auc_roc": float(roc_auc_score(y_true, y_score)),
            "auc_pr": float(average_precision_score(y_true, y_score)),
            "n_studies": int(len(y_true)),
            "n_positive_studies": int(y_true.sum()),
        }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(
            {
                "model": args.model,
                "partition": "val_internal",
                "results": results,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
    