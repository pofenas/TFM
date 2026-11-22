#!/usr/bin/env python3
# audit_descriptive.py
# Auditoría descriptiva inicial de MURA v1.1 a partir de los ficheros de rutas.

from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR.parent / "Data"

TRAIN_PATH = DATA_DIR / "MURA-v1.1_files/train_image_paths.csv"
VALID_PATH = DATA_DIR / "MURA-v1.1_files/valid_image_paths.csv"

COLUMN_NAMES = [
    "dataset",
    "partition",
    "region",
    "patient_id",
    "study_label",
    "image_name",
]


def load_paths_csv(path: Path) -> pd.DataFrame:
    """Lee un fichero de rutas MURA, con una ruta completa por línea."""
    if not path.exists():
        raise FileNotFoundError(f"No se ha encontrado el fichero: {path}")

    with path.open("r", encoding="utf-8") as f:
        routes = [line.strip() for line in f if line.strip()]

    records = []

    for route in routes:
        parts = route.split("/")

        if len(parts) != 6:
            raise ValueError(
                f"Ruta con número inesperado de componentes: {route}"
            )

        dataset, partition, region, patient_id, study_label, image_name = parts

        records.append(
            {
                "dataset": dataset,
                "partition": partition,
                "region": region,
                "patient_id": patient_id,
                "study_label": study_label,
                "image_name": image_name,
            }
        )

    df = pd.DataFrame(records, columns=COLUMN_NAMES)

    if (df["dataset"] != "MURA-v1.1").any():
        raise ValueError(
            f"{path.name}: se han detectado valores inesperados en la primera componente."
        )

    if not df["partition"].isin(["train", "valid"]).all():
        raise ValueError(
            f"{path.name}: se han detectado particiones distintas de train o valid."
        )

    return df


def derive_variables(df: pd.DataFrame) -> pd.DataFrame:
    """Deriva study_id y label a partir de study_label."""
    df = df.copy()

    if not df["study_label"].str.match(r"^study\d+_(positive|negative)$").all():
        raise ValueError(
            "Se han detectado valores inesperados en la columna study_label."
        )

    df["study_id"] = (
    df["patient_id"]
    + "|"
    + df["region"]
    + "|"
    + df["study_label"].str.replace(
        r"_(positive|negative)$", "", regex=True
    )
)

    df["label"] = df["study_label"].str.endswith("_positive").astype(int)

    return df


def study_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Resumen principal: una fila por estudio."""
    studies = (
        df.groupby(["partition", "region", "patient_id", "study_id"], as_index=False)
        .agg(
            label=("label", "first"),
            n_labels=("label", "nunique"),
            n_images=("image_name", "count"),
        )
    )

    inconsistent = studies[studies["n_labels"] != 1]
    if not inconsistent.empty:
        raise ValueError(
            "Se han detectado estudios con más de una etiqueta:\n"
            f"{inconsistent.to_string(index=False)}"
        )

    summary = (
        studies.groupby(["partition", "region"])
        .agg(
            n_studies=("study_id", "count"),
            n_patients=("patient_id", "nunique"),
            n_negative=("label", lambda x: (x == 0).sum()),
            n_positive=("label", lambda x: (x == 1).sum()),
        )
        .reset_index()
    )

    summary["prop_positive"] = (
        summary["n_positive"] / summary["n_studies"]
    ).round(4)

    return summary


def image_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Resumen complementario: una fila por imagen."""
    summary = (
        df.groupby(["partition", "region"])
        .agg(
            n_images=("image_name", "count"),
            n_negative=("label", lambda x: (x == 0).sum()),
            n_positive=("label", lambda x: (x == 1).sum()),
        )
        .reset_index()
    )

    summary["prop_positive"] = (
        summary["n_positive"] / summary["n_images"]
    ).round(4)

    return summary


def leakage_checks(train_df: pd.DataFrame, valid_df: pd.DataFrame) -> dict:
    """Comprueba solapamientos de pacientes y estudios entre train y valid."""
    train_patients = set(train_df["patient_id"])
    valid_patients = set(valid_df["patient_id"])

    train_studies = set(train_df["study_id"])
    valid_studies = set(valid_df["study_id"])

    return {
        "n_patients_train": len(train_patients),
        "n_patients_valid": len(valid_patients),
        "n_patients_shared": len(train_patients & valid_patients),
        "n_studies_train": len(train_studies),
        "n_studies_valid": len(valid_studies),
        "n_studies_shared": len(train_studies & valid_studies),
    }


def main() -> None:
    train_raw = load_paths_csv(TRAIN_PATH)
    valid_raw = load_paths_csv(VALID_PATH)

    train_df = derive_variables(train_raw)
    valid_df = derive_variables(valid_raw)

    all_df = pd.concat([train_df, valid_df], ignore_index=True)

    print("Auditoría descriptiva de MURA v1.1")
    print("=" * 60)

    print("\nResumen principal por estudio")
    print("-" * 60)
    print(study_summary(all_df).to_string(index=False))

    print("\nResumen complementario por imagen")
    print("-" * 60)
    print(image_summary(all_df).to_string(index=False))

    print("\nComprobaciones de solapamiento entre particiones")
    print("-" * 60)
    for key, value in leakage_checks(train_df, valid_df).items():
        print(f"{key}: {value}")

    print("\nResumen global")
    print("-" * 60)
    print(f"Imágenes en train: {len(train_df)}")
    print(f"Imágenes en valid: {len(valid_df)}")
    print(f"Imágenes totales: {len(all_df)}")


if __name__ == "__main__":
    main()