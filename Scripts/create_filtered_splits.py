"""
Genera listados filtrados a partir de splits_v2 y la revisión visual.

- No elimina ni modifica imágenes originales.
- No modifica splits_v2 ni el CSV de revisión.
- Conserva las asignaciones de pacientes y las etiquetas.
- Actualiza n_images en los listados por estudio.
- No permite sobrescribir la carpeta de salida.
"""

from pathlib import Path, PurePosixPath
from datetime import datetime
import hashlib
import json
import shutil
import tempfile

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

SOURCE_DIR = ROOT / "Data" / "splits_v2"
OUTPUT_DIR = ROOT / "Data" / "splits_v3_filtered"

REVIEW_PATH = (
    ROOT
    / "Results"
    / "T6_image_audit"
    / "image_visual_review.csv"
)

PARTITIONS = [
    "train_internal",
    "val_internal",
    "test_final",
]

EXPECTED = {
    "train_internal": {"original": 31350, "excluded": 8},
    "val_internal": {"original": 5458, "excluded": 3},
    "test_final": {"original": 3197, "excluded": 1},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_table(path, required):
    if not path.exists():
        raise FileNotFoundError(f"No se encuentra:\n{path}")

    table = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
    )

    missing = set(required) - set(table.columns)
    require(
        not missing,
        f"Faltan columnas en {path.name}: {sorted(missing)}",
    )

    for column in required:
        require(
            table[column].str.strip().ne("").all(),
            f"Hay valores vacíos en '{column}' de {path.name}.",
        )

    return table


def normalize_path(value):
    text = str(value).strip().replace("\\", "/")
    path = PurePosixPath(text)

    require(
        not path.is_absolute() and ".." not in path.parts,
        f"Ruta no relativa o no segura: {value}",
    )

    parts = path.parts

    if parts[:2] == ("Data", "MURA-v1.1_files"):
        parts = parts[2:]

    if parts and parts[0] == "MURA-v1.1":
        parts = parts[1:]

    require(
        len(parts) == 5 and parts[0] in {"train", "valid"},
        f"Formato de ruta no reconocido: {value}",
    )

    return "/".join(parts)


def sha256_file(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def save_csv(table, directory, filename):
    table.to_csv(
        directory / filename,
        index=False,
        encoding="utf-8-sig",
    )


def main():
    if OUTPUT_DIR.exists():
        raise FileExistsError(
            f"La carpeta de salida ya existe:\n{OUTPUT_DIR}\n"
            "No se sobrescribirá. Revisa su contenido antes de "
            "decidir si necesitas otra versión."
        )

    review = read_table(
        REVIEW_PATH,
        [
            "image_path",
            "partition",
            "region",
            "patient_id",
            "label",
            "review_status",
            "visual_finding",
            "decision",
        ],
    )

    require(
        review["review_status"].eq("reviewed").all(),
        "Hay imágenes pendientes de revisión.",
    )

    require(
        review["decision"].isin(
            {"retain", "pending_decision", "propose_exclusion"}
        ).all(),
        "Hay decisiones no reconocidas.",
    )

    require(
        not review["decision"].eq("pending_decision").any(),
        "Hay decisiones pendientes. Resuélvelas antes del filtrado.",
    )

    review["image_key"] = review["image_path"].map(normalize_path)

    require(
        not review["image_key"].duplicated().any(),
        "Hay imágenes duplicadas en el CSV de revisión.",
    )

    proposals = review.loc[
        review["decision"].eq("propose_exclusion")
    ].copy()

    require(
        len(proposals) == 12,
        f"Se esperaban 12 propuestas y hay {len(proposals)}.",
    )

    require(
        proposals["visual_finding"].eq("apparently_empty").all(),
        "No todas las propuestas corresponden a 'apparently_empty'. "
        "Revisa las decisiones antes de continuar.",
    )

    source_hashes = {
        str(REVIEW_PATH.relative_to(ROOT)): sha256_file(REVIEW_PATH)
    }

    image_tables = {}
    study_tables = {}

    for partition in PARTITIONS:
        image_file = SOURCE_DIR / f"{partition}_images.csv"
        study_file = SOURCE_DIR / f"{partition}.csv"

        images = read_table(
            image_file,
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

        studies = read_table(
            study_file,
            [
                "original_partition",
                "region",
                "patient_id",
                "study_key",
                "label",
                "n_images",
                "partition",
            ],
        )

        require(
            images["partition"].eq(partition).all()
            and studies["partition"].eq(partition).all(),
            f"Asignación de partición incorrecta en {partition}.",
        )

        original_partition = (
            "valid" if partition == "test_final" else "train"
        )

        require(
            images["original_partition"].eq(original_partition).all()
            and studies["original_partition"].eq(
                original_partition
            ).all(),
            f"Procedencia original incorrecta en {partition}.",
        )

        require(
            images["label"].isin({"0", "1"}).all()
            and studies["label"].isin({"0", "1"}).all(),
            f"Hay etiquetas no binarias en {partition}.",
        )

        require(
            not studies["study_key"].duplicated().any(),
            f"Hay estudios duplicados en {partition}.",
        )

        keys = images["image_path"].map(normalize_path)

        require(
            keys.str.split("/").str[0].eq(
                original_partition
            ).all(),
            f"Las rutas tienen una procedencia incorrecta en {partition}.",
        )

        require(
            len(images) == EXPECTED[partition]["original"],
            f"El número original de imágenes no coincide en {partition}.",
        )

        require(
            set(images["study_key"]) == set(studies["study_key"]),
            f"No coinciden los estudios de ambos listados en {partition}.",
        )

        counts = images.groupby("study_key").size()
        declared_counts = pd.to_numeric(
            studies["n_images"],
            errors="raise",
        )

        require(
            declared_counts.eq(
                studies["study_key"].map(counts)
            ).all(),
            f"n_images original no coincide en {partition}.",
        )

        attributes = [
            "original_partition",
            "region",
            "patient_id",
            "label",
            "partition",
        ]

        comparison = images.merge(
            studies[["study_key"] + attributes],
            on="study_key",
            how="left",
            suffixes=("_image", "_study"),
            validate="many_to_one",
        )

        for attribute in attributes:
            require(
                comparison[f"{attribute}_image"].eq(
                    comparison[f"{attribute}_study"]
                ).all(),
                f"No coincide '{attribute}' entre imágenes y estudios "
                f"en {partition}.",
            )

        image_tables[partition] = images
        study_tables[partition] = studies

        for path in [image_file, study_file]:
            source_hashes[str(path.relative_to(ROOT))] = sha256_file(path)

    all_images = pd.concat(
        image_tables.values(),
        ignore_index=True,
    )
    all_images["image_key"] = all_images["image_path"].map(
        normalize_path
    )

    require(
        not all_images["image_key"].duplicated().any(),
        "Hay imágenes repetidas dentro de las particiones o entre ellas.",
    )

    require(
        not all_images.groupby("patient_id")["partition"]
        .nunique().gt(1).any(),
        "Hay pacientes compartidos entre particiones.",
    )

    require(
        not all_images.groupby("study_key")["partition"]
        .nunique().gt(1).any(),
        "Hay estudios compartidos entre particiones.",
    )

    proposal_check = proposals.merge(
        all_images[
            [
                "image_key",
                "original_partition",
                "region",
                "patient_id",
                "label",
            ]
        ],
        on="image_key",
        how="left",
        suffixes=("_review", "_split"),
        indicator=True,
        validate="one_to_one",
    )

    require(
        proposal_check["_merge"].eq("both").all(),
        "Hay propuestas sin correspondencia en los listados.",
    )

    require(
        proposal_check["partition"].eq(
            proposal_check["original_partition"]
        ).all(),
        "No coincide la partición original de alguna propuesta.",
    )

    for attribute in ["region", "patient_id", "label"]:
        require(
            proposal_check[f"{attribute}_review"].eq(
                proposal_check[f"{attribute}_split"]
            ).all(),
            f"No coincide '{attribute}' en alguna propuesta.",
        )

    excluded_keys = set(proposals["image_key"])

    filtered_images = {}
    filtered_studies = {}
    excluded_tables = []
    summary_rows = []

    for partition in PARTITIONS:
        images = image_tables[partition]
        studies = study_tables[partition]

        keys = images["image_path"].map(normalize_path)
        exclusion_mask = keys.isin(excluded_keys)

        excluded = images.loc[exclusion_mask].copy()
        kept = images.loc[~exclusion_mask].copy()

        require(
            len(excluded) == EXPECTED[partition]["excluded"],
            f"Número de exclusiones inesperado en {partition}.",
        )

        require(
            set(kept["patient_id"]) == set(images["patient_id"]),
            f"El filtrado retiraría pacientes completos en {partition}.",
        )

        require(
            set(kept["study_key"]) == set(studies["study_key"]),
            f"El filtrado dejaría estudios vacíos en {partition}.",
        )

        new_counts = kept.groupby("study_key").size()

        updated_studies = studies.copy()
        updated_studies["n_images"] = (
            updated_studies["study_key"].map(new_counts).astype(int)
        )

        require(
            updated_studies["n_images"].sum() == len(kept),
            f"No cuadra la suma de n_images en {partition}.",
        )

        filtered_images[partition] = kept
        filtered_studies[partition] = updated_studies

        excluded["image_key"] = excluded["image_path"].map(
            normalize_path
        )
        excluded = excluded.merge(
            proposals[
                ["image_key", "visual_finding", "decision"]
            ],
            on="image_key",
            how="left",
            validate="one_to_one",
        )
        excluded["exclusion_reason"] = (
            "No recognizable anatomy on visual inspection "
            "of original and contrast-adjusted view"
        )
        excluded_tables.append(excluded)

        summary_rows.append(
            {
                "partition": partition,
                "n_patients": kept["patient_id"].nunique(),
                "n_studies": len(updated_studies),
                "n_images_original": len(images),
                "n_images_excluded": len(excluded),
                "n_images": len(kept),
                "n_normal_studies": int(
                    updated_studies["label"].eq("0").sum()
                ),
                "n_abnormal_studies": int(
                    updated_studies["label"].eq("1").sum()
                ),
            }
        )

    summary = pd.DataFrame(summary_rows)
    summary["pct_abnormal_studies"] = (
        100 * summary["n_abnormal_studies"] / summary["n_studies"]
    )

    exclusions = pd.concat(excluded_tables, ignore_index=True)

    require(
        len(exclusions) == 12,
        "El total final de exclusiones no es 12.",
    )

    temporary_dir = Path(
        tempfile.mkdtemp(
            prefix=".filtered_splits_",
            dir=OUTPUT_DIR.parent,
        )
    )

    try:
        for partition in PARTITIONS:
            save_csv(
                filtered_images[partition],
                temporary_dir,
                f"{partition}_images.csv",
            )
            save_csv(
                filtered_studies[partition],
                temporary_dir,
                f"{partition}.csv",
            )

        save_csv(summary, temporary_dir, "split_summary.csv")
        save_csv(exclusions, temporary_dir, "excluded_images.csv")

        shutil.copy2(
            REVIEW_PATH,
            temporary_dir / "visual_review_snapshot.csv",
        )

        metadata = {
            "created_at": datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            "source_directory": str(SOURCE_DIR.relative_to(ROOT)),
            "output_directory": str(OUTPUT_DIR.relative_to(ROOT)),
            "review_source": str(REVIEW_PATH.relative_to(ROOT)),
            "n_excluded": len(exclusions),
            "n_images_after_filtering": int(summary["n_images"].sum()),
            "patient_assignments_changed": False,
            "study_labels_changed": False,
            "original_images_modified": False,
            "test_final_filtered": True,
            "criterion": (
                "Manual review: apparently_empty and "
                "decision=propose_exclusion"
            ),
            "source_sha256": source_hashes,
        }

        with (temporary_dir / "filter_metadata.json").open(
            "w", encoding="utf-8"
        ) as file:
            json.dump(metadata, file, ensure_ascii=False, indent=2)

        for partition in PARTITIONS:
            for filename, expected_table in [
                (
                    f"{partition}_images.csv",
                    filtered_images[partition],
                ),
                (
                    f"{partition}.csv",
                    filtered_studies[partition],
                ),
            ]:
                written = pd.read_csv(
                    temporary_dir / filename,
                    dtype=str,
                    keep_default_na=False,
                )

                expected_table = (
                    expected_table.astype(str).reset_index(drop=True)
                )

                require(
                    written.equals(expected_table),
                    f"Falló la comprobación de escritura de {filename}.",
                )

        temporary_dir.rename(OUTPUT_DIR)

    except Exception:
        shutil.rmtree(temporary_dir, ignore_errors=True)
        raise

    print("Listados filtrados generados y comprobados.")
    print("\nResumen:")
    print(summary.to_string(index=False))

    print(f"\nTotal de exclusiones: {len(exclusions)}")
    print(
        "Total de imágenes para el análisis: "
        f"{summary['n_images'].sum()}"
    )
    print(f"\nCarpeta de salida:\n{OUTPUT_DIR}")
    print("\nImágenes originales y splits_v2: sin cambios.")


if __name__ == "__main__":
    main()