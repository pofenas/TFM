#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Partición MURA agrupada por paciente.

Ejecución:
    python3 Scripts/create_internal_split.py

Entradas:
    Data/MURA-v1.1_files/train_labeled_studies.csv
    Data/MURA-v1.1_files/train_image_paths.csv
    Data/MURA-v1.1_files/valid_labeled_studies.csv
    Data/MURA-v1.1_files/valid_image_paths.csv

Salidas:
    Data/splits_v2/

Los CSV principales contienen una fila por estudio.
Los CSV *_images.csv contienen una fila por imagen.

No se mueven ni modifican los archivos originales.
La comprobación de rutas no sustituye a la auditoría MD5.
"""

from pathlib import Path, PurePosixPath
from datetime import datetime, timezone
from itertools import combinations
import hashlib
import json
import platform
import re
import sys

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "Data"
MURA_DIR = DATA_DIR / "MURA-v1.1_files"
OUT_DIR = DATA_DIR / "splits_v2"

SEED = 2026
VAL_FRACTION = 0.15

# Orden explícito para elegir el estudio representativo del paciente.
REGIONS = [
    "XR_SHOULDER",
    "XR_HUMERUS",
    "XR_ELBOW",
    "XR_FOREARM",
    "XR_WRIST",
    "XR_HAND",
    "XR_FINGER",
]

REGION_RANK = {region: i for i, region in enumerate(REGIONS)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalize_path(value):
    path = str(value).strip().replace("\\", "/")
    require(bool(path), "Se ha encontrado una ruta vacía.")
    return path.rstrip("/")


def parse_path(value, source):
    """Interpreta rutas de estudios o imágenes con prefijo opcional."""
    path = normalize_path(value)
    parts = PurePosixPath(path).parts

    positions = [
        i for i, part in enumerate(parts)
        if part in {"train", "valid"}
    ]

    require(
        len(positions) == 1,
        f"Ruta sin partición inequívoca: {path}",
    )

    relative_parts = parts[positions[0]:]

    require(
        len(relative_parts) in {4, 5},
        f"Estructura de ruta inesperada: {path}",
    )

    partition, region, patient_id, study_folder = relative_parts[:4]

    require(
        partition == source,
        f"Ruta de {partition} dentro del CSV de {source}: {path}",
    )
    require(
        region in REGION_RANK,
        f"Región no reconocida: {region}",
    )
    require(
        re.fullmatch(r"patient\d+", patient_id) is not None,
        f"Identificador de paciente inesperado: {path}",
    )

    match = re.fullmatch(r"study(\d+)_(negative|positive)", study_folder)

    require(match is not None, f"Carpeta de estudio inesperada: {path}")

    study_number = int(match.group(1))
    path_label = int(match.group(2) == "positive")

    study_path = "/".join(relative_parts[:4])
    relative_path = "/".join(relative_parts)

    return {
        "original_partition": source,
        "region": region,
        "patient_id": patient_id,
        "study_id": f"study{study_number}",
        "study_number": study_number,
        "study_key": f"{patient_id}|{region}|study{study_number}",
        "study_path": study_path,
        "relative_path": relative_path,
        "path_label": path_label,
        "is_image": len(relative_parts) == 5,
    }


def read_csv_checked(path, n_columns):
    require(path.is_file(), f"No existe el archivo: {path}")

    frame = pd.read_csv(
        path,
        header=None,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )

    require(
        frame.shape[1] == n_columns,
        f"{path.name}: se esperaban {n_columns} columnas, "
        f"pero se encontraron {frame.shape[1]}.",
    )
    require(not frame.empty, f"El archivo está vacío: {path}")

    return frame


def load_source(source):
    study_csv = MURA_DIR / f"{source}_labeled_studies.csv"
    image_csv = MURA_DIR / f"{source}_image_paths.csv"

    raw_studies = read_csv_checked(study_csv, 2)
    raw_images = read_csv_checked(image_csv, 1)

    studies = pd.DataFrame([
        parse_path(path, source)
        for path in raw_studies.iloc[:, 0]
    ])

    require(
        not studies["is_image"].any(),
        f"{study_csv.name} contiene rutas de imágenes, no de estudios.",
    )

    labels = pd.to_numeric(raw_studies.iloc[:, 1], errors="raise")
    require(labels.isin([0, 1]).all(), "Etiquetas distintas de 0 y 1.")

    studies["label"] = labels.astype(int).to_numpy()

    require(
        (studies["label"] == studies["path_label"]).all(),
        f"Etiquetas incompatibles con las carpetas en {study_csv.name}.",
    )
    require(
        not studies["study_key"].duplicated().any(),
        f"Hay estudios repetidos en {study_csv.name}.",
    )

    images = pd.DataFrame([
        parse_path(path, source)
        for path in raw_images.iloc[:, 0]
    ])

    require(
        images["is_image"].all(),
        f"{image_csv.name} contiene rutas que no son de imágenes.",
    )
    require(
        not images["relative_path"].duplicated().any(),
        f"Hay rutas de imagen repetidas en {image_csv.name}.",
    )

    require(
        set(images["study_key"]) == set(studies["study_key"]),
        f"Los CSV de imágenes y estudios de {source} no describen "
        "exactamente los mismos estudios.",
    )

    image_counts = images.groupby("study_key").size()
    studies["n_images"] = studies["study_key"].map(image_counts).astype(int)

    images = images.merge(
        studies[["study_key", "label"]],
        on="study_key",
        how="left",
        validate="many_to_one",
    )

    require(
        (images["label"] == images["path_label"]).all(),
        f"Etiquetas inconsistentes en las imágenes de {source}.",
    )

    # Rutas relativas a la raíz local del proyecto.
    images["image_path"] = images["relative_path"].map(
        lambda path: (
            Path("Data") / MURA_DIR.name / Path(path)
        ).as_posix()
    )

    missing = [
        path
        for path in images["image_path"]
        if not (ROOT / path).is_file()
    ]

    require(
        not missing,
        f"Faltan {len(missing)} imágenes de {source}. "
        f"Primeras rutas: {missing[:5]}",
    )

    studies = studies.drop(
        columns=["relative_path", "path_label", "is_image"]
    )

    images = images.drop(
        columns=["relative_path", "path_label", "is_image"]
    )

    return studies, images


def assign_patients(studies):
    """Estratifica por la región y etiqueta del estudio representativo."""
    ordered = studies.assign(
        region_rank=studies["region"].map(REGION_RANK)
    ).sort_values(
        ["patient_id", "region_rank", "study_number"],
        kind="mergesort",
    )

    patients = (
        ordered.drop_duplicates("patient_id")
        [["patient_id", "region", "label", "study_key"]]
        .rename(columns={
            "region": "strat_region",
            "label": "strat_label",
            "study_key": "representative_study_key",
        })
        .sort_values("patient_id")
        .reset_index(drop=True)
    )

    counts = studies.groupby("patient_id").agg(
        n_studies=("study_key", "size"),
        n_images=("n_images", "sum"),
    )

    patients = patients.merge(
        counts,
        on="patient_id",
        validate="one_to_one",
    )

    patients["partition"] = "train_internal"
    rng = np.random.default_rng(SEED)

    for _, group in patients.groupby(
        ["strat_region", "strat_label"], sort=True
    ):
        n_patients = len(group)

        require(
            n_patients >= 2,
            "Hay un estrato representativo con menos de dos pacientes. "
            "Debe revisarse antes de generar las particiones.",
        )

        n_val = int(np.floor(n_patients * VAL_FRACTION + 0.5))
        n_val = min(max(n_val, 1), n_patients - 1)

        selected = rng.choice(
            group.index.to_numpy(),
            size=n_val,
            replace=False,
        )
        patients.loc[selected, "partition"] = "val_internal"

    return patients


def attach_partition(frame, patients):
    result = frame.merge(
        patients[["patient_id", "partition"]],
        on="patient_id",
        how="left",
        validate="many_to_one",
    )
    require(
        result["partition"].notna().all(),
        "Existen registros sin partición asignada.",
    )
    return result


def validate_partitions(studies, images, expected_studies, expected_images):
    names = ["train_internal", "val_internal", "test_final"]

    for column, frame in [
        ("patient_id", studies),
        ("study_key", studies),
        ("image_path", images),
    ]:
        for first, second in combinations(names, 2):
            first_ids = set(
                frame.loc[frame["partition"] == first, column]
            )
            second_ids = set(
                frame.loc[frame["partition"] == second, column]
            )

            require(
                not first_ids.intersection(second_ids),
                f"Solapamiento de {column}: {first} / {second}.",
            )

    require(
        len(studies) == expected_studies,
        "Se han perdido o añadido estudios durante la partición.",
    )
    require(
        len(images) == expected_images,
        "Se han perdido o añadido imágenes durante la partición.",
    )
    require(
        studies["n_images"].sum() == len(images),
        "El recuento de imágenes por estudio no coincide con el inventario.",
    )

    for name in names:
        subset = studies.loc[studies["partition"] == name]

        require(not subset.empty, f"Partición vacía: {name}")
        require(
            set(subset["region"]) == set(REGIONS),
            f"No están las siete regiones en {name}.",
        )

        for region in REGIONS:
            labels = set(
                subset.loc[subset["region"] == region, "label"]
            )
            require(
                labels == {0, 1},
                f"Falta alguna clase en {name}, {region}.",
            )


def build_summaries(studies, images):
    rows = []

    for name in ["train_internal", "val_internal", "test_final"]:
        subset = studies.loc[studies["partition"] == name]
        n_images = int((images["partition"] == name).sum())

        rows.append({
            "partition": name,
            "n_patients": subset["patient_id"].nunique(),
            "n_studies": len(subset),
            "n_images": n_images,
            "n_normal_studies": int((subset["label"] == 0).sum()),
            "n_abnormal_studies": int((subset["label"] == 1).sum()),
            "pct_abnormal_studies": 100 * subset["label"].mean(),
        })

    summary = pd.DataFrame(rows)

    rows = []
    internal = studies.loc[
        studies["partition"].isin(["train_internal", "val_internal"])
    ]

    for region in REGIONS:
        for label in [0, 1]:
            subset = internal.loc[
                (internal["region"] == region)
                & (internal["label"] == label)
            ]

            train = subset.loc[subset["partition"] == "train_internal"]
            val = subset.loc[subset["partition"] == "val_internal"]

            rows.append({
                "region": region,
                "label": label,
                "label_name": "abnormal" if label else "normal",
                "train_internal_studies": len(train),
                "val_internal_studies": len(val),
                "total_internal_studies": len(subset),
                "val_internal_pct": 100 * len(val) / len(subset),
                "train_internal_images": int(train["n_images"].sum()),
                "val_internal_images": int(val["n_images"].sum()),
            })

    return summary, pd.DataFrame(rows)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    require(
        not OUT_DIR.exists(),
        f"Ya existe {OUT_DIR}. No se sobrescribirá. "
        "Renombra esa carpeta antes de repetir la ejecución.",
    )

    print("Leyendo estudios e imágenes del train original...")
    train_studies, train_images = load_source("train")

    print("Leyendo estudios e imágenes del valid original...")
    test_studies, test_images = load_source("valid")

    require(
        set(train_studies["region"]) == set(REGIONS),
        "El train original no contiene exactamente las siete regiones.",
    )
    require(
        set(test_studies["region"]) == set(REGIONS),
        "El valid original no contiene exactamente las siete regiones.",
    )

    print("Asignando pacientes a entrenamiento y validación interna...")
    patients = assign_patients(train_studies)

    internal_studies = attach_partition(train_studies, patients)
    internal_images = attach_partition(train_images, patients)

    test_studies["partition"] = "test_final"
    test_images["partition"] = "test_final"

    studies = pd.concat(
        [internal_studies, test_studies], ignore_index=True
    )
    images = pd.concat(
        [internal_images, test_images], ignore_index=True
    )

    print("Comprobando exclusividad, cobertura y recuentos...")
    validate_partitions(
        studies,
        images,
        expected_studies=len(train_studies) + len(test_studies),
        expected_images=len(train_images) + len(test_images),
    )

    summary, region_summary = build_summaries(studies, images)

    validation_patients = patients["partition"].eq("val_internal")
    validation_studies = internal_studies["partition"].eq("val_internal")
    validation_images = internal_images["partition"].eq("val_internal")

    fractions = {
        "patients": float(validation_patients.mean()),
        "studies": float(validation_studies.mean()),
        "images": float(validation_images.mean()),
    }

    source_paths = [
        MURA_DIR / f"{source}_{suffix}.csv"
        for source in ["train", "valid"]
        for suffix in ["labeled_studies", "image_paths"]
    ]

    metadata = {
        "script_version": "2.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": SEED,
        "grouping": "patient_id",
        "validation_target_fraction": VAL_FRACTION,
        "target_unit": "patients within representative strata",
        "actual_validation_fractions": fractions,
        "stratification": "representative region and label per patient",
        "representative_study_rule": (
            "First study sorted by explicit region order "
            "and numeric study number"
        ),
        "region_order": REGIONS,
        "sampling_rule": (
            "Round half up within each representative stratum; "
            "at least one patient in each internal partition"
        ),
        "test_source": "valid original, unchanged",
        "sources_sha256": {
            path.relative_to(ROOT).as_posix(): sha256_file(path)
            for path in source_paths
        },
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "pandas_version": pd.__version__,
        "integrity_scope": (
            "File existence, unique listed paths, label consistency, "
            "complete assignment and no shared identifiers. "
            "No content-hash duplicate audit."
        ),
    }

    report = "\n".join([
        "PARTICIÓN MURA POR PACIENTE",
        "",
        summary.to_string(index=False),
        "",
        "Distribución interna por región y etiqueta:",
        region_summary.to_string(index=False),
        "",
        "Proporción real de validación interna:",
        f"Pacientes: {100 * fractions['patients']:.4f} %",
        f"Estudios: {100 * fractions['studies']:.4f} %",
        f"Imágenes: {100 * fractions['images']:.4f} %",
        "",
        "Comprobaciones superadas:",
        "- Rutas de imágenes existentes.",
        "- Estudios e imágenes sin rutas/identificadores repetidos.",
        "- Etiquetas coherentes con las carpetas de estudio.",
        "- Todos los estudios tienen imágenes listadas.",
        "- Ningún paciente compartido entre particiones.",
        "- Ningún estudio compartido entre particiones.",
        "- Ninguna ruta de imagen compartida entre particiones.",
        "- Siete regiones y ambas clases en cada partición.",
        "- Todos los estudios e imágenes quedan asignados.",
        "- valid original se mantiene íntegro como test_final.",
        "",
        "Límite de esta comprobación:",
        "No descarta imágenes idénticas con nombres distintos.",
        "La auditoría de duplicados por contenido es independiente.",
        "",
        "La estratificación usa un estudio representativo por paciente.",
        "La tabla informa la distribución real de TODOS sus estudios.",
    ])

    print("Guardando resultados...")
    OUT_DIR.mkdir(parents=True, exist_ok=False)

    for name in ["train_internal", "val_internal", "test_final"]:
        studies.loc[studies["partition"] == name].sort_values(
            ["patient_id", "region", "study_number"]
        ).to_csv(OUT_DIR / f"{name}.csv", index=False)

        images.loc[images["partition"] == name].sort_values(
            ["patient_id", "region", "study_number", "image_path"]
        ).to_csv(OUT_DIR / f"{name}_images.csv", index=False)

    patients.to_csv(OUT_DIR / "patient_assignments.csv", index=False)
    summary.to_csv(OUT_DIR / "split_summary.csv", index=False)
    region_summary.to_csv(
        OUT_DIR / "region_label_summary.csv", index=False
    )

    with (OUT_DIR / "split_metadata.json").open(
        "w", encoding="utf-8"
    ) as handle:
        json.dump(metadata, handle, ensure_ascii=False, indent=2)

    (OUT_DIR / "split_report.txt").write_text(report, encoding="utf-8")

    print()
    print(report)
    print(f"\nResultados guardados en: {OUT_DIR}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, pd.errors.ParserError) as error:
        print(f"\nERROR: {error}", file=sys.stderr)
        sys.exit(1)