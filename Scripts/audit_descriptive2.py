#!/usr/bin/env python3
# auditoria_descriptiva.py
# Auditoría descriptiva de MURA v1.1 con rutas relativas al proyecto.

import os
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent

DATA_ROOT = PROJECT_ROOT / "data"
MURA_ROOT = DATA_ROOT / "MURA-v1.1"

METADATA_DIR = PROJECT_ROOT / "metadata"
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = RESULTS_DIR / "figures"

TRAIN_PATH = MURA_ROOT / "train_image_paths.csv"
VALID_PATH = MURA_ROOT / "valid_image_paths.csv"

COLUMN_NAMES = [
    "dataset",
    "partition",
    "region",
    "patient_id",
    "study_label",
    "image_name",
]

METADATA_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def load_paths_csv(path: Path) -> pd.DataFrame:
    with path.open("r", encoding="utf-8") as f:
        routes = [line.strip() for line in f if line.strip()]

    records = []

    for route in routes:
        parts = route.split("/")

        if len(parts) != 6:
            raise ValueError(f"Ruta con número inesperado de componentes: {route}")

        dataset, partition, region, patient_id, study_label, image_name = parts

        records.append(
            {
                "dataset": dataset,
                "partition": partition,
                "region": region,
                "patient_id": patient_id,
                "study_label": study_label,
                "image_name": image_name,
                "relative_path": route,
                "absolute_path": str((DATA_ROOT / route).resolve()),
            }
        )

    df = pd.DataFrame(records)

    if (df["dataset"] != "MURA-v1.1").any():
        raise ValueError(f"{path.name}: valores inesperados en la primera componente.")

    if not df["partition"].isin(["train", "valid"]).all():
        raise ValueError(f"{path.name}: particiones distintas de train o valid.")

    df["file_exists"] = df["absolute_path"].apply(os.path.exists)
    df["duplicate_path"] = df.duplicated(subset=["relative_path"], keep=False)

    return df


def derive_variables(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if not df["study_label"].str.match(r"^study\d+_(positive|negative)$").all():
        raise ValueError("Valores inesperados en study_label.")

    df["study_id"] = (
        df["patient_id"]
        + "|"
        + df["region"]
        + "|"
        + df["study_label"].str.replace(r"_(positive|negative)$", "", regex=True)
    )

    df["label"] = df["study_label"].str.endswith("_positive").astype(int)
    df["label_text"] = df["label"].map({0: "negative", 1: "positive"})

    return df


def study_summary(df: pd.DataFrame) -> pd.DataFrame:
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
            "Estudios con más de una etiqueta:\n"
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

    summary["prop_positive"] = (summary["n_positive"] / summary["n_studies"]).round(4)
    return summary


def image_summary(df: pd.DataFrame) -> pd.DataFrame:
    summary = (
        df.groupby(["partition", "region"])
        .agg(
            n_images=("image_name", "count"),
            n_negative=("label", lambda x: (x == 0).sum()),
            n_positive=("label", lambda x: (x == 1).sum()),
        )
        .reset_index()
    )

    summary["prop_positive"] = (summary["n_positive"] / summary["n_images"]).round(4)
    return summary


def leakage_checks(train_df: pd.DataFrame, valid_df: pd.DataFrame) -> dict:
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


def build_report(train_df, valid_df, all_df, studies_df, leakage):
    lines = [
        "AUDITORÍA DESCRIPTIVA - MURA v1.1",
        "=" * 60,
        f"Imágenes totales: {len(all_df)}",
        f"Estudios totales: {studies_df['study_id'].nunique()}",
        f"Pacientes únicos: {all_df['patient_id'].nunique()}",
        f"Imágenes con archivo existente: {all_df['file_exists'].sum()}",
        f"Imágenes con archivo inexistente: {(~all_df['file_exists']).sum()}",
        f"Rutas duplicadas: {all_df['duplicate_path'].sum()}",
        "",
    ]

    for split, df in [("TRAIN", train_df), ("VALID", valid_df)]:
        lines.extend(
            [
                f"SPLIT: {split}",
                f"Imágenes: {len(df)}",
                f"Estudios: {df['study_id'].nunique()}",
                f"Pacientes: {df['patient_id'].nunique()}",
                "Recuento por etiqueta:",
                df["label_text"].value_counts().to_string(),
                "Proporción por etiqueta:",
                (df["label_text"].value_counts(normalize=True) * 100).round(2).to_string(),
                "Recuento por región anatómica:",
                df["region"].value_counts().to_string(),
                "",
            ]
        )

    lines.extend(
        [
            "RESUMEN POR ESTUDIO",
            "-" * 60,
            study_summary(all_df).to_string(index=False),
            "",
            "RESUMEN POR IMAGEN",
            "-" * 60,
            image_summary(all_df).to_string(index=False),
            "",
            "COMPROBACIONES DE SOLAPAMIENTO",
            "-" * 60,
        ]
    )

    for key, value in leakage.items():
        lines.append(f"{key}: {value}")

    return "\n".join(lines)


def main() -> None:
    train_df = derive_variables(load_paths_csv(TRAIN_PATH))
    valid_df = derive_variables(load_paths_csv(VALID_PATH))
    all_df = pd.concat([train_df, valid_df], ignore_index=True)

    studies_df = (
        all_df.groupby(
            ["partition", "region", "patient_id", "study_id", "label", "label_text"],
            as_index=False,
        )
        .agg(n_images=("image_name", "count"))
    )

    all_df.to_csv(METADATA_DIR / "metadata_images.csv", index=False)
    studies_df.to_csv(METADATA_DIR / "metadata_studies.csv", index=False)

    leakage = leakage_checks(train_df, valid_df)
    report = build_report(train_df, valid_df, all_df, studies_df, leakage)

    with open(RESULTS_DIR / "auditoria_descriptiva_mura.txt", "w", encoding="utf-8") as f:
        f.write(report + "\n")

    print(report)

    plt.figure(figsize=(10, 5))
    sns.countplot(data=all_df, x="region", hue="label_text")
    plt.title("Distribución de imágenes por región anatómica y etiqueta")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "distribucion_region_etiqueta.png", dpi=300)
    plt.close()

    plt.figure(figsize=(7, 5))
    sns.countplot(data=all_df, x="partition", hue="label_text")
    plt.title("Distribución de imágenes por partición y etiqueta")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "distribucion_partition_etiqueta.png", dpi=300)
    plt.close()

    print("\nArchivos generados:")
    print(METADATA_DIR / "metadata_images.csv")
    print(METADATA_DIR / "metadata_studies.csv")
    print(RESULTS_DIR / "auditoria_descriptiva_mura.txt")
    print(FIGURES_DIR / "distribucion_region_etiqueta.png")
    print(FIGURES_DIR / "distribucion_partition_etiqueta.png")


if __name__ == "__main__":
    main()
