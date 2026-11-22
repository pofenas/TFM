#!/usr/bin/env python3

from pathlib import Path

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
MURA_DIR = PROJECT_DIR / "Data" / "MURA-v1.1_files"
RESULTS_DIR = PROJECT_DIR / "Results"

EXPECTED_COUNTS = {
    "train": {"images": 36808, "studies": 13457},
    "valid": {"images": 3197, "studies": 1199},
}

IMAGE_COLUMNS = [
    "partition",
    "region",
    "patient_id",
    "study_id",
    "study_label",
    "label",
    "image_name",
    "image_path",
]

STUDY_ATTRIBUTES = [
    "partition",
    "region",
    "patient_id",
    "study_label",
    "label",
]


def load_image_metadata(partition: str) -> pd.DataFrame:
    """Construye los metadatos de imágenes desde un listado de rutas."""
    list_path = MURA_DIR / f"{partition}_image_paths.csv"
    records = []

    with list_path.open("r", encoding="utf-8-sig") as handle:
        for line_number, line in enumerate(handle, start=1):
            route = line.strip()

            if not route:
                raise ValueError(
                    f"{list_path.name}, línea {line_number}: línea vacía."
                )

            parts = route.split("/")

            if len(parts) != 6 or any(not part for part in parts):
                raise ValueError(
                    f"{list_path.name}, línea {line_number}: "
                    f"estructura no válida: {route!r}"
                )

            (
                dataset,
                route_partition,
                region,
                patient_id,
                study_label,
                image_name,
            ) = parts

            if dataset != "MURA-v1.1":
                raise ValueError(
                    f"{list_path.name}, línea {line_number}: "
                    f"prefijo inesperado: {dataset!r}"
                )

            if route_partition != partition:
                raise ValueError(
                    f"{list_path.name}, línea {line_number}: "
                    f"se esperaba {partition!r}, "
                    f"pero aparece {route_partition!r}."
                )

            records.append(
                {
                    "partition": route_partition,
                    "region": region,
                    "patient_id": patient_id,
                    "study_label": study_label,
                    "image_name": image_name,
                    "image_path": "/".join(parts[1:]),
                }
            )

    if not records:
        raise ValueError(f"El listado está vacío: {list_path}")

    images = pd.DataFrame(records)

    valid_labels = images["study_label"].str.fullmatch(
        r"study\d+_(negative|positive)"
    )

    if not valid_labels.all():
        examples = images.loc[
            ~valid_labels, "study_label"
        ].head().tolist()
        raise ValueError(f"Etiquetas de estudio no válidas: {examples}")

    study_number = images["study_label"].str.replace(
        r"_(negative|positive)$", "", regex=True
    )

    images["study_id"] = (
        images["patient_id"]
        + "|"
        + images["region"]
        + "|"
        + study_number
    )

    images["label"] = (
        images["study_label"].str.endswith("_positive").astype(int)
    )

    return images[IMAGE_COLUMNS]


def build_study_metadata(images: pd.DataFrame) -> pd.DataFrame:
    """Comprueba la consistencia por estudio y cuenta sus imágenes."""
    consistency = (
        images.groupby("study_id")[STUDY_ATTRIBUTES].nunique(dropna=False)
    )

    inconsistent = consistency.gt(1).any(axis=1)

    if inconsistent.any():
        examples = consistency.loc[inconsistent].head()
        raise ValueError(
            "Estudios con atributos inconsistentes:\n"
            f"{examples.to_string()}"
        )

    studies = (
        images.groupby("study_id", as_index=False)
        .agg(
            partition=("partition", "first"),
            region=("region", "first"),
            patient_id=("patient_id", "first"),
            study_label=("study_label", "first"),
            label=("label", "first"),
            n_images=("image_path", "size"),
        )
    )

    return studies[
        [
            "partition",
            "region",
            "patient_id",
            "study_id",
            "study_label",
            "label",
            "n_images",
        ]
    ]


def validate_metadata(
    images: pd.DataFrame,
    studies: pd.DataFrame,
) -> None:
    """Valida las tablas antes de escribir los archivos."""
    for name, table in (("imágenes", images), ("estudios", studies)):
        if table.isna().any().any():
            raise ValueError(f"La tabla de {name} contiene valores nulos.")

        text_columns = table.select_dtypes(include="object")

        if text_columns.apply(
            lambda column: column.str.strip().eq("")
        ).any().any():
            raise ValueError(f"La tabla de {name} contiene campos vacíos.")

    if images["image_path"].duplicated().any():
        raise ValueError("Hay rutas de imagen duplicadas.")

    if studies["study_id"].duplicated().any():
        raise ValueError("Hay identificadores de estudio duplicados.")

    if not images["study_id"].isin(studies["study_id"]).all():
        raise ValueError("Hay imágenes sin estudio correspondiente.")

    if not studies["n_images"].gt(0).all():
        raise ValueError("Hay estudios sin imágenes.")

    if studies["n_images"].sum() != len(images):
        raise ValueError("La suma de imágenes por estudio no coincide.")

    for partition, expected in EXPECTED_COUNTS.items():
        n_images = images["partition"].eq(partition).sum()
        n_studies = studies["partition"].eq(partition).sum()

        if n_images != expected["images"]:
            raise ValueError(
                f"{partition}: {n_images} imágenes; "
                f"se esperaban {expected['images']}."
            )

        if n_studies != expected["studies"]:
            raise ValueError(
                f"{partition}: {n_studies} estudios; "
                f"se esperaban {expected['studies']}."
            )

    # Contrastar los recuentos por región y etiqueta entre ambas tablas.
    image_counts = (
        images.groupby(["partition", "region", "label"])
        .size()
        .rename("n_images")
        .sort_index()
    )

    study_image_counts = (
        studies.groupby(["partition", "region", "label"])["n_images"]
        .sum()
        .sort_index()
    )

    pd.testing.assert_series_equal(
        image_counts,
        study_image_counts,
        check_dtype=False,
    )


def main() -> None:
    images = pd.concat(
        [
            load_image_metadata("train"),
            load_image_metadata("valid"),
        ],
        ignore_index=True,
    )

    studies = build_study_metadata(images)
    validate_metadata(images, studies)

    images = images.sort_values(
        ["partition", "region", "patient_id", "study_id", "image_name"]
    ).reset_index(drop=True)

    studies = studies.sort_values(
        ["partition", "region", "patient_id", "study_id"]
    ).reset_index(drop=True)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    images_path = RESULTS_DIR / "metadata_images.csv"
    studies_path = RESULTS_DIR / "metadata_studies.csv"

    images.to_csv(images_path, index=False, encoding="utf-8")
    studies.to_csv(studies_path, index=False, encoding="utf-8")

    print("Generación de metadatos — T4")
    print("=" * 60)
    print("Validaciones superadas.")
    print(f"Filas en metadata_images.csv: {len(images)}")
    print(f"Filas en metadata_studies.csv: {len(studies)}")
    print(f"Suma de n_images por estudio: {studies['n_images'].sum()}")

    print("\nArchivos generados:")
    print(images_path)
    print(studies_path)

    print("\nPrimeras filas de metadatos de imágenes:")
    print(images.head(3).to_string(index=False))

    print("\nPrimeras filas de metadatos de estudios:")
    print(studies.head(3).to_string(index=False))


if __name__ == "__main__":
    main()