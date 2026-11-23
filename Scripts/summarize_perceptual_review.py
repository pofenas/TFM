"""
Resume la revisión visual del punto 27.

Comprueba las decisiones registradas y genera un informe
de los pares marcados como duplicate.

Ejecución:
    python3 summarize_perceptual_review.py
"""

from pathlib import Path
from datetime import datetime
import json

import pandas as pd


ROOT = Path.cwd().resolve().parent

AUDIT_DIR = (
    ROOT / "Results" / "T6_image_audit" / "point27"
)

REVIEW_DIR = AUDIT_DIR / "visual_review_round2"
REVIEW_PATH = REVIEW_DIR / "visual_review_pairs.csv"

OUTPUT_DIR = AUDIT_DIR / "visual_review_summary"
SPLITS = ROOT / "Data" / "splits_v4_deduplicated"

PARTITIONS = [
    "train_internal",
    "val_internal",
    "test_final",
]

VALID_DECISIONS = {
    "different",
    "duplicate",
    "uncertain",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path):
    require(
        path.exists(),
        f"No se encuentra:\n{path}",
    )

    return pd.read_csv(
        path, dtype=str, keep_default_na=False
    )


def load_review():
    review = read_csv(REVIEW_PATH)

    required = {
        "pair_id",
        "decision",
        "phash_distance",
        "region",
        "cross_partition",
        "same_study",
        "image_path_a",
        "image_path_b",
        "study_key_a",
        "study_key_b",
        "partition_a",
        "partition_b",
        "label_a",
        "label_b",
    }

    require(
        required.issubset(review.columns),
        f"Columnas insuficientes en:\n{REVIEW_PATH}",
    )

    review["decision"] = (
        review["decision"].str.strip().str.lower()
    )

    pending = review.loc[review["decision"].eq("")]

    require(
        pending.empty,
        "Hay pares sin decisión:\n"
        + ", ".join(pending["pair_id"]),
    )

    invalid = review.loc[
        ~review["decision"].isin(VALID_DECISIONS)
    ]

    require(
        invalid.empty,
        "Hay decisiones no válidas:\n"
        + ", ".join(invalid["pair_id"]),
    )

    return review


def load_images():
    tables = []

    for partition in PARTITIONS:
        path = SPLITS / f"{partition}_images.csv"
        table = read_csv(path)

        require(
            {
                "image_path",
                "study_key",
                "patient_id",
                "region",
                "label",
                "partition",
            }.issubset(table.columns),
            f"Columnas insuficientes en:\n{path}",
        )

        tables.append(table)

    images = pd.concat(tables, ignore_index=True)

    require(
        not images["image_path"].duplicated().any(),
        "Hay rutas repetidas en splits_v4_deduplicated.",
    )

    return images.set_index("image_path")


def enrich_review(review, images):
    for suffix in ["a", "b"]:
        for column in [
            "patient_id",
            "study_key",
            "partition",
            "region",
            "label",
        ]:
            review[f"{column}_{suffix}"] = review[
                f"image_path_{suffix}"
            ].map(images[column])

    review["same_patient"] = (
        review["patient_id_a"]
        == review["patient_id_b"]
    )

    review["same_label"] = (
        review["label_a"] == review["label_b"]
    )

    review["cross_partition"] = (
        review["partition_a"] != review["partition_b"]
    )

    review["same_study"] = (
        review["study_key_a"] == review["study_key_b"]
    )

    return review


def main():
    require(
        not OUTPUT_DIR.exists(),
        f"Ya existe:\n{OUTPUT_DIR}\n"
        "No se sobrescribirá el resumen anterior.",
    )

    OUTPUT_DIR.mkdir(parents=True)

    review = load_review()
    images = load_images()
    review = enrich_review(review, images)

    duplicates = review.loc[
        review["decision"].eq("duplicate")
    ].copy()

    summary = (
        review.groupby("decision", as_index=False)
        .size()
        .rename(columns={"size": "n_pairs"})
    )

    summary.to_csv(
        OUTPUT_DIR / "decision_summary.csv", index=False
    )

    review.to_csv(
        OUTPUT_DIR / "review_with_patient_context.csv",
        index=False,
        encoding="utf-8-sig",
    )

    duplicates.to_csv(
        OUTPUT_DIR / "duplicate_pairs.csv",
        index=False,
        encoding="utf-8-sig",
    )

    patient_groups = (
        duplicates.groupby(
            [
                "same_patient",
                "cross_partition",
                "same_study",
                "same_label",
            ],
            as_index=False,
        ).size()
        .rename(columns={"size": "n_duplicate_pairs"})
    )

    patient_groups.to_csv(
        OUTPUT_DIR / "duplicate_pair_context.csv",
        index=False,
    )

    manifest = {
        "created_at": datetime.now().astimezone().isoformat(),
        "status": "visual_review_summarized",
        "review_file": str(REVIEW_PATH),
        "n_pairs_reviewed": len(review),
        "n_different": int(
            review["decision"].eq("different").sum()
        ),
        "n_duplicate": len(duplicates),
        "n_uncertain": int(
            review["decision"].eq("uncertain").sum()
        ),
        "n_same_patient_duplicate_pairs": int(
            duplicates["same_patient"].sum()
        ),
        "n_cross_patient_duplicate_pairs": int(
            (~duplicates["same_patient"]).sum()
        ),
        "n_cross_partition_duplicate_pairs": int(
            duplicates["cross_partition"].sum()
        ),
        "note": (
            "Duplicate means visually identical or an evident "
            "perceptual copy; patient identity and exclusion "
            "require further review"
        ),
        "outputs": [
            "decision_summary.csv",
            "review_with_patient_context.csv",
            "duplicate_pairs.csv",
            "duplicate_pair_context.csv",
        ],
    }

    with (OUTPUT_DIR / "manifest.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(manifest, file, ensure_ascii=False, indent=2)

    print("RESUMEN DE DECISIONES")
    print(summary.to_string(index=False))

    print("\nCONTEXTO DE LOS PARES MARCADOS COMO DUPLICATE")
    print(patient_groups.to_string(index=False))

    if duplicates.empty:
        print("\nNo hay pares marcados como duplicate.")
    else:
        columns = [
            "pair_id",
            "phash_distance",
            "region",
            "same_patient",
            "cross_partition",
            "same_study",
            "same_label",
            "patient_id_a",
            "patient_id_b",
            "study_key_a",
            "study_key_b",
            "partition_a",
            "partition_b",
            "label_a",
            "label_b",
        ]

        print("\nPARES MARCADOS COMO DUPLICATE")
        print(
            duplicates[columns].to_string(index=False)
        )

    print(f"\nResultados:\n{OUTPUT_DIR}")
    print(
        "\nEste script no modifica splits_v4_deduplicated."
    )


if __name__ == "__main__":
    main()