"""
Localiza las exclusiones propuestas en las particiones de splits_v2.

No modifica imágenes, revisiones ni archivos de partición.
"""

from pathlib import Path, PurePosixPath

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

SPLIT_DIR = ROOT / "Data" / "splits_v2"
AUDIT_DIR = ROOT / "Results" / "T6_image_audit"
REVIEW_PATH = AUDIT_DIR / "image_visual_review.csv"
OUTPUT_DIR = AUDIT_DIR / "exclusion_impact"

SPLIT_FILES = {
    "train_internal": "train_internal_images.csv",
    "val_internal": "val_internal_images.csv",
    "test_final": "test_final_images.csv",
}


def read_csv_checked(path, required):
    if not path.exists():
        raise FileNotFoundError(f"No se encuentra:\n{path}")

    df = pd.read_csv(path, dtype=str, keep_default_na=False)

    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(
            f"Faltan columnas en {path.name}: {sorted(missing)}"
        )

    for column in required:
        if df[column].str.strip().eq("").any():
            raise ValueError(
                f"Hay valores vacíos en '{column}' de {path.name}."
            )

    return df


def normalize_image_path(value):
    """
    Genera una clave relativa común para comparar rutas.

    Admite:
        train/...
        valid/...
        MURA-v1.1/train/...
        MURA-v1.1/valid/...
        Data/MURA-v1.1_files/train/...
        Data/MURA-v1.1_files/valid/...

    No modifica los archivos de entrada.
    """
    text = str(value).strip().replace("\\", "/")
    path = PurePosixPath(text)

    if path.is_absolute() or ".." in path.parts:
        raise ValueError(
            f"Ruta no relativa o no segura: {value}"
        )

    parts = path.parts

    if parts[:2] == ("Data", "MURA-v1.1_files"):
        parts = parts[2:]

    if parts and parts[0] == "MURA-v1.1":
        parts = parts[1:]

    if not parts or parts[0] not in {"train", "valid"}:
        raise ValueError(
            f"Formato de image_path no reconocido: {value}"
        )

    if len(parts) != 5:
        raise ValueError(
            "Se esperaban cinco componentes: "
            "partición/región/paciente/estudio/imagen. "
            f"Ruta recibida: {value}"
        )

    return "/".join(parts)


def main():
    review = read_csv_checked(
        REVIEW_PATH,
        [
            "image_path",
            "partition",
            "region",
            "patient_id",
            "label",
            "review_status",
            "decision",
        ],
    )

    if not review["review_status"].eq("reviewed").all():
        raise ValueError("Todavía hay imágenes pendientes de revisión.")

    allowed_decisions = {
        "retain",
        "pending_decision",
        "propose_exclusion",
    }

    if not review["decision"].isin(allowed_decisions).all():
        raise ValueError("Hay decisiones no reconocidas en la revisión.")

    review["image_key"] = review["image_path"].map(
        normalize_image_path
    )

    if review["image_key"].duplicated().any():
        raise ValueError("Hay imágenes duplicadas en el CSV de revisión.")

    split_tables = []

    for expected_partition, filename in SPLIT_FILES.items():
        table = read_csv_checked(
            SPLIT_DIR / filename,
            [
                "original_partition",
                "region",
                "patient_id",
                "study_key",
                "label",
                "image_path",
                "partition",
            ],
        )

        if not table["partition"].eq(expected_partition).all():
            raise ValueError(
                f"La columna partition de {filename} no coincide "
                f"con '{expected_partition}'."
            )

        expected_original = (
            "valid" if expected_partition == "test_final" else "train"
        )

        if not table["original_partition"].eq(expected_original).all():
            raise ValueError(
                f"original_partition no es coherente en {filename}."
            )

        table["image_key"] = table["image_path"].map(
            normalize_image_path
        )

        path_partition = table["image_key"].str.split("/").str[0]

        if not path_partition.eq(table["original_partition"]).all():
            raise ValueError(
                f"Las rutas no concuerdan con original_partition "
                f"en {filename}."
            )

        split_tables.append(table)

    splits = pd.concat(split_tables, ignore_index=True)

    if splits["image_key"].duplicated().any():
        raise ValueError(
            "Hay imágenes duplicadas dentro de las particiones "
            "o compartidas entre ellas."
        )

    patient_partitions = splits.groupby("patient_id")[
        "partition"
    ].nunique()

    if patient_partitions.gt(1).any():
        raise ValueError(
            "Hay pacientes asignados a más de una partición."
        )

    study_consistency = splits.groupby("study_key")[
        ["partition", "region", "patient_id", "label"]
    ].nunique()

    if study_consistency.gt(1).any().any():
        raise ValueError(
            "Hay study_key con asignaciones o metadatos inconsistentes."
        )

    lookup = splits[
        [
            "image_key",
            "partition",
            "original_partition",
            "region",
            "patient_id",
            "label",
            "study_key",
        ]
    ].rename(
        columns={
            "partition": "analysis_partition",
            "region": "split_region",
            "patient_id": "split_patient_id",
            "label": "split_label",
            "study_key": "split_study_key",
        }
    )

    mapped = review.merge(
        lookup,
        on="image_key",
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    unmatched = mapped.loc[mapped["_merge"].ne("both")]

    if not unmatched.empty:
        paths = "\n".join(unmatched["image_path"].tolist())
        raise ValueError(
            "Hay imágenes revisadas sin correspondencia "
            f"en las particiones:\n{paths}"
        )

    checks = {
        "partition": "original_partition",
        "region": "split_region",
        "patient_id": "split_patient_id",
        "label": "split_label",
    }

    for review_column, split_column in checks.items():
        if not mapped[review_column].eq(mapped[split_column]).all():
            raise ValueError(
                f"No coincide '{review_column}' entre "
                "la revisión y las particiones."
            )

    mapped = mapped.drop(columns=["_merge"])

    proposed = mapped.loc[
        mapped["decision"].eq("propose_exclusion")
    ].copy()

    marked = splits.copy()
    marked["proposed_exclusion"] = marked["image_key"].isin(
        proposed["image_key"]
    )

    studies = (
        marked.groupby(["partition", "study_key"], as_index=False)
        .agg(
            original_partition=("original_partition", "first"),
            region=("region", "first"),
            patient_id=("patient_id", "first"),
            label=("label", "first"),
            n_images_original=("image_key", "size"),
            n_proposed_exclusion=("proposed_exclusion", "sum"),
        )
        .rename(columns={"partition": "analysis_partition"})
    )

    studies["n_images_if_applied"] = (
        studies["n_images_original"]
        - studies["n_proposed_exclusion"]
    )

    studies["would_be_empty"] = studies[
        "n_images_if_applied"
    ].eq(0)

    affected = studies.loc[
        studies["n_proposed_exclusion"].gt(0)
    ].copy()

    summary = (
        studies.groupby("analysis_partition")
        .agg(
            n_images_original=("n_images_original", "sum"),
            n_proposed_exclusion=("n_proposed_exclusion", "sum"),
            n_images_if_applied=("n_images_if_applied", "sum"),
            n_studies_affected=(
                "n_proposed_exclusion",
                lambda values: int(values.gt(0).sum()),
            ),
            n_studies_would_be_empty=("would_be_empty", "sum"),
        )
        .reindex(list(SPLIT_FILES))
        .reset_index()
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    outputs = {
        "visual_review_mapped_to_splits.csv": mapped,
        "proposed_exclusions_by_split.csv": proposed,
        "affected_studies_by_split.csv": affected,
        "impact_summary_by_split.csv": summary,
    }

    for filename, table in outputs.items():
        table.to_csv(
            OUTPUT_DIR / filename,
            index=False,
            encoding="utf-8-sig",
        )

    print(f"Imágenes revisadas y localizadas: {len(mapped)}")
    print(f"Propuestas de exclusión localizadas: {len(proposed)}")

    print("\nResumen por partición:")
    print(summary.to_string(index=False))

    print("\nEstudios afectados:")
    print(
        affected.sort_values(
            ["analysis_partition", "region", "patient_id"]
        ).to_string(index=False)
    )

    print(f"\nInformes guardados en:\n{OUTPUT_DIR}")
    print("\nNo se ha aplicado ninguna exclusión.")


if __name__ == "__main__":
    main()