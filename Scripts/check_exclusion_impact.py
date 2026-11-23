"""
Comprueba el impacto de las exclusiones propuestas por revisión visual.

No modifica imágenes, metadatos ni particiones.
Los resultados describen un escenario hipotético de exclusión.
"""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

METADATA_PATH = ROOT / "Results" / "metadata_images.csv"
AUDIT_DIR = ROOT / "Results" / "T6_image_audit"
REVIEW_PATH = AUDIT_DIR / "image_visual_review.csv"
OUTPUT_DIR = AUDIT_DIR / "exclusion_impact"

STUDY_KEYS = ["partition", "study_id"]


def read_table(path, required_columns):
    if not path.exists():
        raise FileNotFoundError(f"No se encuentra:\n{path}")

    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
    )

    missing = set(required_columns) - set(df.columns)
    if missing:
        raise ValueError(
            f"Faltan columnas en {path.name}: {sorted(missing)}"
        )

    for column in required_columns:
        if df[column].str.strip().eq("").any():
            raise ValueError(
                f"Hay valores vacíos en '{column}' de {path.name}."
            )

    if df["image_path"].duplicated().any():
        raise ValueError(f"Hay rutas duplicadas en {path.name}.")

    return df


def main():
    metadata = read_table(
        METADATA_PATH,
        [
            "partition",
            "region",
            "patient_id",
            "study_id",
            "label",
            "image_path",
        ],
    )

    review = read_table(
        REVIEW_PATH,
        [
            "partition",
            "study_id",
            "image_path",
            "review_status",
        ],
    )

    required_review = {
        "visual_finding",
        "review_notes",
        "decision",
    }

    missing = required_review - set(review.columns)
    if missing:
        raise ValueError(
            f"Faltan columnas de revisión: {sorted(missing)}"
        )

    if not review["review_status"].eq("reviewed").all():
        raise ValueError(
            "Hay imágenes pendientes de revisión. "
            "Completa la revisión antes de generar este informe."
        )

    allowed_decisions = {
        "retain",
        "pending_decision",
        "propose_exclusion",
    }

    if not review["decision"].isin(allowed_decisions).all():
        raise ValueError(
            "Hay decisiones vacías o no reconocidas en el CSV de revisión."
        )

    comparison = review.merge(
        metadata[["image_path", "partition", "study_id"]],
        on="image_path",
        how="left",
        suffixes=("_review", "_metadata"),
        indicator=True,
        validate="one_to_one",
    )

    if not comparison["_merge"].eq("both").all():
        raise ValueError(
            "Hay imágenes del CSV de revisión que no están "
            "en metadata_images.csv."
        )

    for column in ["partition", "study_id"]:
        if not comparison[f"{column}_review"].eq(
            comparison[f"{column}_metadata"]
        ).all():
            raise ValueError(
                f"No coincide '{column}' entre revisión y metadatos."
            )

    consistency = metadata.groupby(STUDY_KEYS)[
        ["region", "patient_id", "label"]
    ].nunique()

    if consistency.gt(1).any().any():
        raise ValueError(
            "Hay estudios con región, paciente o etiqueta inconsistentes."
        )

    proposals = review.loc[
        review["decision"].eq("propose_exclusion"),
        [
            "image_path",
            "visual_finding",
            "review_notes",
            "decision",
        ],
    ].copy()

    marked = metadata.merge(
        proposals,
        on="image_path",
        how="left",
        validate="one_to_one",
    )

    marked["proposed_exclusion"] = (
        marked["decision"].eq("propose_exclusion")
    )

    studies = (
        marked.groupby(STUDY_KEYS, as_index=False)
        .agg(
            region=("region", "first"),
            patient_id=("patient_id", "first"),
            label=("label", "first"),
            n_images_original=("image_path", "size"),
            n_proposed_exclusion=("proposed_exclusion", "sum"),
        )
    )

    studies["n_images_if_applied"] = (
        studies["n_images_original"]
        - studies["n_proposed_exclusion"]
    )

    studies["would_be_empty"] = (
        studies["n_images_if_applied"].eq(0)
    )

    affected = studies.loc[
        studies["n_proposed_exclusion"].gt(0)
    ].copy()

    affected = affected.sort_values(
        ["partition", "region", "patient_id", "study_id"]
    )

    empty_studies = affected.loc[
        affected["would_be_empty"]
    ].copy()

    affected_keys = affected[STUDY_KEYS]

    affected_images = marked.merge(
        affected_keys,
        on=STUDY_KEYS,
        how="inner",
        validate="many_to_one",
    )

    affected_images["hypothetical_action"] = (
        affected_images["proposed_exclusion"].map(
            {
                True: "propose_exclusion",
                False: "not_proposed_for_exclusion",
            }
        )
    )

    affected_images = affected_images.sort_values(
        STUDY_KEYS + ["image_path"]
    )

    summary = (
        studies.groupby(["partition", "region"], as_index=False)
        .agg(
            n_images_original=("n_images_original", "sum"),
            n_proposed_exclusion=("n_proposed_exclusion", "sum"),
            n_images_if_applied=("n_images_if_applied", "sum"),
            n_studies_original=("study_id", "size"),
            n_studies_affected=(
                "n_proposed_exclusion",
                lambda values: int(values.gt(0).sum()),
            ),
            n_studies_would_be_empty=("would_be_empty", "sum"),
        )
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    outputs = {
        "affected_studies.csv": affected,
        "images_in_affected_studies.csv": affected_images,
        "studies_without_images_if_applied.csv": empty_studies,
        "impact_summary_by_original_partition_region.csv": summary,
    }

    for filename, table in outputs.items():
        table.to_csv(
            OUTPUT_DIR / filename,
            index=False,
            encoding="utf-8-sig",
        )

    print(f"Imágenes revisadas: {len(review)}")
    print(f"Propuestas de exclusión: {len(proposals)}")
    print(f"Estudios afectados: {len(affected)}")
    print(
        "Estudios que quedarían sin imágenes: "
        f"{len(empty_studies)}"
    )

    print("\nDetalle de estudios afectados:")

    if affected.empty:
        print("No hay propuestas de exclusión.")
    else:
        print(
            affected[
                [
                    "partition",
                    "region",
                    "patient_id",
                    "study_id",
                    "label",
                    "n_images_original",
                    "n_proposed_exclusion",
                    "n_images_if_applied",
                    "would_be_empty",
                ]
            ].to_string(index=False)
        )

    print(f"\nResultados guardados en:\n{OUTPUT_DIR}")
    print("\nNo se ha aplicado ninguna exclusión.")


if __name__ == "__main__":
    main()