"""
Inspecciona los estudios afectados por duplicados perceptuales.

No modifica splits_v4_deduplicated ni las imágenes originales.

Ejecución:
    python3 inspect_perceptual_duplicate_studies.py
"""

from pathlib import Path
from datetime import datetime
import json

import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path.cwd().resolve().parent

AUDIT_DIR = ROOT / "Results" / "T6_image_audit" / "point27"
DUPLICATES_PATH = (
    AUDIT_DIR / "visual_review_summary" / "duplicate_pairs.csv"
)
HASHES_PATH = AUDIT_DIR / "image_perceptual_hashes.csv"
SPLITS = ROOT / "Data" / "splits_v4_deduplicated"

OUTPUT_DIR = AUDIT_DIR / "duplicate_study_inspection"
SHEETS_DIR = OUTPUT_DIR / "study_sheets"

PARTITIONS = [
    "train_internal",
    "val_internal",
    "test_final",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def read_csv(path):
    require(
        path.exists(),
        f"No se encuentra:\n{path}",
    )

    return pd.read_csv(
        path, dtype=str, keep_default_na=False
    )


def load_duplicates():
    duplicates = read_csv(DUPLICATES_PATH)

    required = {
        "pair_id",
        "study_key_a",
        "study_key_b",
        "image_path_a",
        "image_path_b",
        "same_patient",
        "cross_partition",
        "same_study",
    }

    require(
        required.issubset(duplicates.columns),
        f"Columnas insuficientes en:\n{DUPLICATES_PATH}",
    )

    require(
        len(duplicates) == 11,
        "Se esperaban 11 pares marcados como duplicate.",
    )

    return duplicates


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

    return images


def load_hashes():
    hashes = read_csv(HASHES_PATH)

    required = {
        "image_path",
        "study_key",
        "sha256",
        "phash",
        "dhash",
    }

    require(
        required.issubset(hashes.columns),
        f"Columnas insuficientes en:\n{HASHES_PATH}",
    )

    require(
        not hashes["image_path"].duplicated().any(),
        "Hay rutas repetidas en el archivo de hashes.",
    )

    return hashes


def create_sheet(study, images, number):
    subset = images.loc[
        images["study_key"].eq(study)
    ].sort_values("image_path")

    records = subset.to_dict("records")

    for start in range(0, len(records), 6):
        page_number = start // 6 + 1

        page = Image.new("RGB", (1500, 1240), "white")
        draw = ImageDraw.Draw(page)

        heading = (
            f"ESTUDIO {number:02d} | {study} | "
            f"{records[0]['partition']} | "
            f"etiqueta={records[0]['label']} | "
            f"{len(records)} imagenes | pagina {page_number}"
        )

        draw.text(
            (20, 15), heading, fill="black", font=font(20)
        )

        for slot, row in enumerate(records[start:start + 6]):
            x = (slot % 3) * 500
            y = 100 + (slot // 3) * 560

            with Image.open(ROOT / row["image_path"]) as im:
                preview = ImageOps.exif_transpose(im).convert("L")
                preview.thumbnail((470, 490))
                preview = preview.convert("RGB")

            draw.rectangle(
                [x + 10, y, x + 490, y + 500],
                fill="black",
            )

            page.paste(
                preview,
                (
                    x + 10 + (480 - preview.width) // 2,
                    y + (500 - preview.height) // 2,
                ),
            )

            draw.text(
                (x + 15, y + 510),
                Path(row["image_path"]).name,
                fill="black",
                font=font(19),
            )

        filename = (
            f"study_{number:02d}_"
            f"{study.replace('|', '_')}_"
            f"page_{page_number:02d}.jpg"
        )

        page.save(SHEETS_DIR / filename, quality=95)


def main():
    require(
        not OUTPUT_DIR.exists(),
        f"Ya existe:\n{OUTPUT_DIR}\n"
        "No se sobrescribirá la inspección anterior.",
    )

    OUTPUT_DIR.mkdir(parents=True)
    SHEETS_DIR.mkdir()

    duplicates = load_duplicates()
    images = load_images()
    hashes = load_hashes()

    affected_studies = sorted(
        set(duplicates["study_key_a"])
        | set(duplicates["study_key_b"])
    )

    require(
        len(affected_studies) == 12,
        "Se esperaban 12 estudios afectados.",
    )

    affected_images = images.loc[
        images["study_key"].isin(affected_studies)
    ].copy()

    affected_hashes = hashes.loc[
        hashes["study_key"].isin(affected_studies)
    ].copy()

    require(
        set(affected_images["image_path"])
        == set(affected_hashes["image_path"]),
        "Las imágenes afectadas no coinciden con los hashes.",
    )

    merged = affected_images.merge(
        affected_hashes[
            ["image_path", "sha256", "phash", "dhash"]
        ],
        on="image_path",
        validate="one_to_one",
    )

    study_summary = (
        merged.groupby(
            [
                "study_key",
                "patient_id",
                "region",
                "label",
                "partition",
            ],
            as_index=False,
        )
        .agg(
            n_images=("image_path", "size"),
            n_unique_sha256=("sha256", "nunique"),
            n_unique_phash=("phash", "nunique"),
        )
    )

    study_summary["n_redundant_sha_copies"] = (
        study_summary["n_images"]
        - study_summary["n_unique_sha256"]
    )

    study_summary["n_redundant_phash_copies"] = (
        study_summary["n_images"]
        - study_summary["n_unique_phash"]
    )

    study_summary.to_csv(
        OUTPUT_DIR / "affected_study_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    within_sha = (
        merged.groupby(
            ["study_key", "sha256"], as_index=False
        ).agg(
            n_images=("image_path", "size"),
            image_paths=("image_path", lambda x: "|".join(sorted(x))),
        )
    )

    within_sha = within_sha.loc[
        within_sha["n_images"].gt(1)
    ]

    within_sha.to_csv(
        OUTPUT_DIR / "within_study_sha_duplicates.csv",
        index=False,
        encoding="utf-8-sig",
    )

    within_phash = (
        merged.groupby(
            ["study_key", "phash"], as_index=False
        ).agg(
            n_images=("image_path", "size"),
            image_paths=("image_path", lambda x: "|".join(sorted(x))),
        )
    )

    within_phash = within_phash.loc[
        within_phash["n_images"].gt(1)
    ]

    within_phash.to_csv(
        OUTPUT_DIR / "within_study_phash_duplicates.csv",
        index=False,
        encoding="utf-8-sig",
    )

    cross_sha = (
        merged.groupby("sha256", as_index=False)
        .agg(
            n_images=("image_path", "size"),
            n_studies=("study_key", "nunique"),
            studies=("study_key", lambda x: "|".join(sorted(set(x)))),
            image_paths=(
                "image_path",
                lambda x: "|".join(sorted(x)),
            ),
        )
    )

    cross_sha = cross_sha.loc[
        cross_sha["n_studies"].gt(1)
    ]

    cross_sha.to_csv(
        OUTPUT_DIR / "cross_study_sha_duplicates.csv",
        index=False,
        encoding="utf-8-sig",
    )

    cross_phash = (
        merged.groupby("phash", as_index=False)
        .agg(
            n_images=("image_path", "size"),
            n_studies=("study_key", "nunique"),
            studies=("study_key", lambda x: "|".join(sorted(set(x)))),
            image_paths=(
                "image_path",
                lambda x: "|".join(sorted(x)),
            ),
        )
    )

    cross_phash = cross_phash.loc[
        cross_phash["n_studies"].gt(1)
    ]

    cross_phash.to_csv(
        OUTPUT_DIR / "cross_study_phash_duplicates.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Generando láminas de los 12 estudios afectados...")

    index_records = []

    for number, study in enumerate(
        affected_studies, start=1
    ):
        create_sheet(study, images, number)

        subset = images.loc[
            images["study_key"].eq(study)
        ]

        index_records.append(
            {
                "study_key": study,
                "n_images": len(subset),
                "patient_id": subset["patient_id"].iloc[0],
                "region": subset["region"].iloc[0],
                "partition": subset["partition"].iloc[0],
                "label": subset["label"].iloc[0],
            }
        )

    pd.DataFrame(index_records).to_csv(
        OUTPUT_DIR / "study_sheet_index.csv",
        index=False,
        encoding="utf-8-sig",
    )

    manifest = {
        "created_at": datetime.now().astimezone().isoformat(),
        "status": "inspection_generated",
        "n_duplicate_pairs": len(duplicates),
        "n_affected_studies": len(affected_studies),
        "n_affected_images": len(affected_images),
        "same_study_duplicate_pairs": int(
            duplicates["same_study"].eq("True").sum()
        ),
        "cross_study_duplicate_pairs": int(
            duplicates["same_study"].eq("False").sum()
        ),
        "cross_patient_duplicate_pairs": int(
            duplicates["same_patient"].eq("False").sum()
        ),
        "note": (
            "Inspection only; no exclusions or list changes "
            "have been applied"
        ),
        "outputs": [
            "affected_study_summary.csv",
            "within_study_sha_duplicates.csv",
            "within_study_phash_duplicates.csv",
            "cross_study_sha_duplicates.csv",
            "cross_study_phash_duplicates.csv",
            "study_sheet_index.csv",
            "study_sheets/",
        ],
    }

    with (OUTPUT_DIR / "manifest.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(manifest, file, ensure_ascii=False, indent=2)

    print("\nRESUMEN DE ESTUDIOS AFECTADOS")
    print(study_summary.to_string(index=False))

    print(
        f"\nDuplicados SHA dentro del mismo estudio: "
        f"{len(within_sha)}"
    )
    print(
        f"Duplicados pHash dentro del mismo estudio: "
        f"{len(within_phash)}"
    )
    print(
        f"Duplicados SHA entre estudios: "
        f"{len(cross_sha)}"
    )
    print(
        f"Duplicados pHash entre estudios: "
        f"{len(cross_phash)}"
    )

    print(f"\nLáminas:\n{SHEETS_DIR}")
    print(f"Resultados:\n{OUTPUT_DIR}")
    print(
        "\nEste script no modifica splits_v4_deduplicated."
    )


if __name__ == "__main__":
    main()