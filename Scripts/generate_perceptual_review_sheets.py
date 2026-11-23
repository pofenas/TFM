"""
Genera las láminas de revisión visual del punto 27.

Criterio:
- Todos los pares con phash_distance 0 fuera de finger.
- Hasta 10 pares por región para phash_distance 2.
- Hasta 10 pares por región para phash_distance 4.
- Prioriza pares entre particiones.
- Excluye imágenes retiradas en splits_v4_deduplicated.
- Excluye los pares de finger ya revisados visualmente.

Ejecución:
    python3 generate_perceptual_review_sheets.py
"""

from pathlib import Path
from datetime import datetime
import hashlib
import json

import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path.cwd().resolve().parent

AUDIT_DIR = ROOT / "Results" / "T6_image_audit" / "point27"
PAIRS_PATH = AUDIT_DIR / "candidate_pairs_for_review.csv"
FINGER_REVIEW_DIR = AUDIT_DIR / "finger_visual_review"

OUTPUT_DIR = AUDIT_DIR / "visual_review_round2"
SHEETS_DIR = OUTPUT_DIR / "sheets"

SPLITS = ROOT / "Data" / "splits_v4_deduplicated"
PARTITIONS = ["train_internal", "val_internal", "test_final"]

REVIEWED_REGION = "XR_FINGER"
SAMPLE_DISTANCES = [2, 4]
SAMPLE_PER_REGION = 10
SEED = 20261123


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


def load_pairs():
    pairs = read_csv(PAIRS_PATH)

    pairs.columns = [
        column.strip().lower() for column in pairs.columns
    ]

    required = {
        "image_path_a",
        "image_path_b",
        "phash_distance",
        "region_a",
        "region_b",
        "partition_a",
        "partition_b",
        "study_key_a",
        "study_key_b",
        "label_a",
        "label_b",
    }

    require(
        required.issubset(pairs.columns),
        f"Columnas insuficientes en:\n{PAIRS_PATH}",
    )

    pairs["phash_distance"] = pd.to_numeric(
        pairs["phash_distance"], errors="raise"
    ).astype(int)

    require(
        (pairs["phash_distance"] >= 0).all(),
        "Hay distancias pHash negativas.",
    )

    return pairs


def load_reviewed_finger_pairs(pairs):
    reviewed_paths = set()

    for path in sorted(
        FINGER_REVIEW_DIR.rglob("finger_pair_review.csv")
    ):
        table = read_csv(path)

        require(
            {
                "image_path_a",
                "image_path_b",
                "review_decision",
            }.issubset(table.columns),
            f"Columnas insuficientes en:\n{path}",
        )

        for row in table.to_dict("records"):
            reviewed_paths.add(
                (
                    row["image_path_a"],
                    row["image_path_b"],
                )
            )

    mask = pairs.apply(
        lambda row: (
            row["image_path_a"],
            row["image_path_b"],
        ) in reviewed_paths,
        axis=1,
    )

    return pairs.loc[~mask].copy(), int(mask.sum())


def load_current_images():
    tables = []

    for partition in PARTITIONS:
        path = SPLITS / f"{partition}_images.csv"

        require(
            path.exists(),
            f"No se encuentra el listado actual:\n{path}",
        )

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

        require(
            not table["image_path"].duplicated().any(),
            f"Hay rutas repetidas en:\n{path}",
        )

        tables.append(table)

    images = pd.concat(tables, ignore_index=True)

    require(
        not images["image_path"].duplicated().any(),
        "Hay rutas repetidas entre particiones.",
    )

    return images.set_index("image_path")


def annotate_pairs(pairs, images):
    for suffix in ["a", "b"]:
        for column in [
            "study_key",
            "patient_id",
            "partition",
            "region",
            "label",
        ]:
            pairs[f"{column}_{suffix}"] = pairs[
                f"image_path_{suffix}"
            ].map(images[column])

    missing = pairs[
        pairs["study_key_a"].isna()
        | pairs["study_key_b"].isna()
    ]

    require(
        missing.empty,
        "Hay pares con imágenes ausentes en "
        "splits_v4_deduplicated.",
    )

    pairs["cross_partition"] = (
        pairs["partition_a"] != pairs["partition_b"]
    )

    pairs["same_study"] = (
        pairs["study_key_a"] == pairs["study_key_b"]
    )

    return pairs


def select_pairs(pairs):
    pending = pairs.loc[
        ~pairs["region_a"].eq(REVIEWED_REGION)
        & ~pairs["region_b"].eq(REVIEWED_REGION)
    ].copy()

    distance_zero = pending.loc[
        pending["phash_distance"].eq(0)
    ].copy()

    sampled = select_sampled_pairs(pending)

    selection = pd.concat(
        [distance_zero, sampled],
        ignore_index=True,
    )

    require(
        not selection[
            ["image_path_a", "image_path_b"]
        ].duplicated().any(),
        "Se ha seleccionado un par repetido.",
    )

    return selection, distance_zero, sampled


def select_sampled_pairs(pending):
    candidates = pending.loc[
        pending["phash_distance"].isin(SAMPLE_DISTANCES)
    ].copy()

    candidates["_priority"] = (
        ~candidates["cross_partition"]
    ).astype(int)

    candidates["_random"] = candidates[
        "image_path_a"
    ].map(
        lambda value: int(
            hashlib.sha256(
                f"{SEED}|{value}".encode()
            ).hexdigest()[:16],
            16,
        )
    )

    candidates = candidates.sort_values(
        [
            "phash_distance",
            "_priority",
            "region_a",
            "_random",
            "image_path_a",
            "image_path_b",
        ]
    )

    counts = {
        distance: {
            region: 0
            for region in sorted(
                candidates["region_a"].unique()
            )
        }
        for distance in SAMPLE_DISTANCES
    }

    selected = []

    for row in candidates.to_dict("records"):
        distance = row["phash_distance"]
        region = row["region_a"]

        if counts[distance][region] >= SAMPLE_PER_REGION:
            continue

        selected.append(row)
        counts[distance][region] += 1

    return pd.DataFrame(selected)


def pair_filename(number, row):
    return (
        f"pair_{number:04d}_"
        f"{row['region_a'].lower()}_"
        f"d{row['phash_distance']:02d}.jpg"
    )


def create_sheet(number, row, path):
    page = Image.new("RGB", (1500, 720), "white")
    draw = ImageDraw.Draw(page)

    heading = (
        f"PAR {number:04d} | {row['region_a']} | "
        f"phash_distance={row['phash_distance']} | "
        f"entre_particiones={row['cross_partition']} | "
        f"mismo_estudio={row['same_study']}"
    )

    draw.text((20, 15), heading, fill="black", font=font(21))

    for slot, suffix in enumerate(["a", "b"]):
        x = slot * 750
        image_path = row[f"image_path_{suffix}"]

        with Image.open(ROOT / image_path) as im:
            preview = ImageOps.exif_transpose(im).convert("L")
            preview.thumbnail((700, 600))
            preview = preview.convert("RGB")

        draw.rectangle(
            [x + 15, 60, x + 735, 670],
            fill="black",
        )

        page.paste(
            preview,
            (
                x + 15 + (720 - preview.width) // 2,
                60 + (610 - preview.height) // 2,
            ),
        )

        draw.text(
            (x + 20, 675),
            f"{suffix.upper()}: {Path(image_path).name}",
            fill="black",
            font=font(19),
        )

    page.save(path, quality=95)


def main():
    require(
        not OUTPUT_DIR.exists(),
        f"Ya existe:\n{OUTPUT_DIR}\n"
        "No se sobrescribirá la revisión anterior.",
    )

    OUTPUT_DIR.mkdir(parents=True)
    SHEETS_DIR.mkdir()

    pairs = load_pairs()
    images = load_current_images()

    pairs, n_reviewed_finger = load_reviewed_finger_pairs(
        pairs
    )
    pairs = annotate_pairs(pairs, images)

    selection, distance_zero, sampled = select_pairs(pairs)

    records = []

    for number, row in enumerate(
        selection.to_dict("records"), start=1
    ):
        filename = pair_filename(number, row)
        sheet_path = SHEETS_DIR / filename

        create_sheet(number, row, sheet_path)

        records.append(
            {
                "pair_id": f"PAIR_{number:04d}",
                "sheet_file": f"sheets/{filename}",
                "phash_distance": row["phash_distance"],
                "region": row["region_a"],
                "cross_partition": row["cross_partition"],
                "same_study": row["same_study"],
                "image_path_a": row["image_path_a"],
                "image_path_b": row["image_path_b"],
                "study_key_a": row["study_key_a"],
                "study_key_b": row["study_key_b"],
                "partition_a": row["partition_a"],
                "partition_b": row["partition_b"],
                "label_a": row["label_a"],
                "label_b": row["label_b"],
                "decision": "",
                "notes": "",
            }
        )

    review = pd.DataFrame(records)

    review.to_csv(
        OUTPUT_DIR / "visual_review_pairs.csv",
        index=False,
        encoding="utf-8-sig",
    )

    distance_zero.to_csv(
        OUTPUT_DIR / "distance_zero_pairs_pending.csv",
        index=False,
        encoding="utf-8-sig",
    )

    sampled.to_csv(
        OUTPUT_DIR / "sampled_distance_2_4_pairs.csv",
        index=False,
        encoding="utf-8-sig",
    )

    summary = (
        selection.groupby(
            ["region_a", "region_b", "phash_distance"],
            as_index=False,
        ).size()
        .rename(columns={"size": "n_pairs"})
    )

    summary.to_csv(
        OUTPUT_DIR / "selection_summary.csv", index=False
    )

    manifest = {
        "created_at": datetime.now().astimezone().isoformat(),
        "status": "sheets_generated",
        "source_pairs_file": str(PAIRS_PATH),
        "source_splits": str(SPLITS),
        "image_identity_column": "image_path",
        "finger_pairs_previously_reviewed": n_reviewed_finger,
        "distance_zero_pairs_selected": len(distance_zero),
        "sampled_pairs_selected": len(sampled),
        "total_pairs_selected": len(selection),
        "sample_per_region": SAMPLE_PER_REGION,
        "sample_distances": SAMPLE_DISTANCES,
        "seed": SEED,
        "selection_rule": (
            "All non-finger phash-distance-0 pairs; up to 10 "
            "cross-partition-first pairs per region for "
            "phash distances 2 and 4"
        ),
        "note": (
            "Perceptual-hash proximity is a screening signal, "
            "not proof of duplication; visual review governs "
            "any exclusion"
        ),
        "outputs": [
            "visual_review_pairs.csv",
            "distance_zero_pairs_pending.csv",
            "sampled_distance_2_4_pairs.csv",
            "selection_summary.csv",
            "sheets/",
        ],
    }

    with (OUTPUT_DIR / "manifest.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(manifest, file, ensure_ascii=False, indent=2)

    print("RESUMEN DE SELECCIÓN")
    print(summary.to_string(index=False))

    print(
        f"\nPares de finger previamente revisados y excluidos: "
        f"{n_reviewed_finger}"
    )
    print(
        f"Pares con distancia 0 seleccionados: "
        f"{len(distance_zero)}"
    )
    print(
        f"Pares muestreados con distancia 2 o 4: "
        f"{len(sampled)}"
    )
    print(f"Total de pares para revisar: {len(selection)}")

    print(f"\nLáminas:\n{SHEETS_DIR}")
    print(f"Registro de revisión:\n{OUTPUT_DIR}")
    print(
        "\nEn visual_review_pairs.csv, registra decision "
        "como 'different', 'duplicate' o 'uncertain'."
    )
    print(
        "No modifiques splits_v4_deduplicated desde este script."
    )


if __name__ == "__main__":
    main()