"""
Resumen regional de los candidatos del punto 27.

Entrada:
- image_perceptual_hashes.csv
- candidate_pairs_for_review.csv

Analiza candidatos no idénticos como archivo.
No confirma duplicados ni modifica particiones.
"""

from pathlib import Path
from datetime import datetime
from itertools import combinations_with_replacement
import json

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

INPUT_DIR = ROOT / "Results" / "T6_image_audit" / "point27"
OUTPUT_DIR = INPUT_DIR / "regional_summary"

IMAGES_PATH = INPUT_DIR / "image_perceptual_hashes.csv"
PAIRS_PATH = INPUT_DIR / "candidate_pairs_for_review.csv"

DISTANCES = [0, 2, 4]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_table(path, required):
    require(path.exists(), f"No se encuentra:\n{path}")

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

    return table


def unique_images(pairs):
    return set(pairs["image_key_a"]) | set(pairs["image_key_b"])


def rate_per_million(n_candidates, n_possible):
    if n_possible == 0:
        return np.nan

    return 1_000_000 * n_candidates / n_possible


def load_data():
    images = read_table(
        IMAGES_PATH,
        ["image_key", "region", "partition", "patient_id", "label"],
    )

    pairs = read_table(
        PAIRS_PATH,
        [
            "image_key_a",
            "image_key_b",
            "region_a",
            "region_b",
            "partition_a",
            "partition_b",
            "patient_id_a",
            "patient_id_b",
            "label_a",
            "label_b",
            "phash_distance",
            "same_file_sha256",
        ],
    )

    require(
        len(images) == 39993,
        f"Se esperaban 39993 imágenes, pero hay {len(images)}.",
    )

    require(
        not images["image_key"].duplicated().any(),
        "Hay claves de imagen repetidas.",
    )

    for column in ["image_key", "region", "partition"]:
        require(
            images[column].str.strip().ne("").all(),
            f"Hay valores vacíos en {column}.",
        )

    pairs["phash_distance"] = pd.to_numeric(
        pairs["phash_distance"], errors="raise"
    )

    require(
        pairs["phash_distance"].isin(DISTANCES).all(),
        "Se han encontrado distancias distintas de 0, 2 y 4. "
        "Revisa DISTANCES antes de continuar.",
    )

    require(
        pairs["same_file_sha256"].str.lower().eq("false").all(),
        "La tabla contiene pares exactos o valores no reconocidos. "
        "Debe utilizarse candidate_pairs_for_review.csv.",
    )

    require(
        pairs["image_key_a"].ne(pairs["image_key_b"]).all(),
        "Hay pares que comparan una imagen consigo misma.",
    )

    canonical_pairs = [
        tuple(sorted((a, b)))
        for a, b in zip(pairs["image_key_a"], pairs["image_key_b"])
    ]

    require(
        len(canonical_pairs) == len(set(canonical_pairs)),
        "Hay pares repetidos.",
    )

    indexed = images.set_index("image_key")

    for side in ["a", "b"]:
        keys = pairs[f"image_key_{side}"]

        require(
            keys.isin(indexed.index).all(),
            f"Hay imágenes del lado {side} sin correspondencia.",
        )

        for column in ["region", "partition", "patient_id", "label"]:
            expected = keys.map(indexed[column])

            require(
                expected.eq(pairs[f"{column}_{side}"]).all(),
                f"No coincide {column} en el lado {side}.",
            )

    pairs["cross_partition"] = (
        pairs["partition_a"] != pairs["partition_b"]
    )

    pairs["cross_region"] = (
        pairs["region_a"] != pairs["region_b"]
    )

    pairs["cross_patient"] = (
        pairs["patient_id_a"] != pairs["patient_id_b"]
    )

    pairs["label_conflict"] = (
        pairs["label_a"] != pairs["label_b"]
    )

    pairs["region_1"] = [
        min(a, b)
        for a, b in zip(pairs["region_a"], pairs["region_b"])
    ]

    pairs["region_2"] = [
        max(a, b)
        for a, b in zip(pairs["region_a"], pairs["region_b"])
    ]

    return images, pairs


def region_summary(images, pairs):
    records = []

    for region, region_images in images.groupby("region", sort=True):
        keys = set(region_images["image_key"])
        n_images = len(keys)

        involved = pairs.loc[
            pairs["region_a"].eq(region)
            | pairs["region_b"].eq(region)
        ]

        same_region = pairs.loc[
            pairs["region_a"].eq(region)
            & pairs["region_b"].eq(region)
        ]

        cross_partition = involved.loc[
            involved["cross_partition"]
        ]

        n_unique = len(unique_images(involved) & keys)
        n_unique_cross = len(
            unique_images(cross_partition) & keys
        )

        possible = n_images * (n_images - 1) // 2

        record = {
            "region": region,
            "n_images": n_images,
            "n_candidate_pairs_involving_region": len(involved),
            "n_same_region_candidate_pairs": len(same_region),
            "n_cross_region_candidate_pairs": int(
                involved["cross_region"].sum()
            ),
            "n_unique_images_in_candidates": n_unique,
            "pct_images_in_candidates": (
                100 * n_unique / n_images
            ),
            "n_cross_partition_candidate_pairs": len(
                cross_partition
            ),
            "n_unique_images_in_cross_partition_candidates": (
                n_unique_cross
            ),
            "pct_images_in_cross_partition_candidates": (
                100 * n_unique_cross / n_images
            ),
            "n_possible_same_region_pairs": possible,
            "same_region_candidates_per_million_possible": (
                rate_per_million(len(same_region), possible)
            ),
        }

        for distance in DISTANCES:
            record[f"n_same_region_distance_{distance}"] = int(
                same_region["phash_distance"].eq(distance).sum()
            )

        records.append(record)

    return pd.DataFrame(records)


def region_pair_summary(images, pairs):
    counts = images.groupby("region").size().to_dict()
    partition_counts = (
        images.groupby(["region", "partition"]).size().to_dict()
    )
    partitions = sorted(images["partition"].unique())

    records = []

    for region_a, region_b in combinations_with_replacement(
        sorted(counts), 2
    ):
        n_a = counts[region_a]
        n_b = counts[region_b]

        if region_a == region_b:
            possible = n_a * (n_a - 1) // 2

            within_partition_possible = sum(
                partition_counts.get((region_a, partition), 0)
                * (
                    partition_counts.get((region_a, partition), 0)
                    - 1
                )
                // 2
                for partition in partitions
            )
        else:
            possible = n_a * n_b

            within_partition_possible = sum(
                partition_counts.get((region_a, partition), 0)
                * partition_counts.get((region_b, partition), 0)
                for partition in partitions
            )

        cross_partition_possible = (
            possible - within_partition_possible
        )

        selected = pairs.loc[
            pairs["region_1"].eq(region_a)
            & pairs["region_2"].eq(region_b)
        ]

        for distance in DISTANCES:
            subset = selected.loc[
                selected["phash_distance"].eq(distance)
            ]

            n_cross = int(subset["cross_partition"].sum())

            records.append(
                {
                    "region_a": region_a,
                    "region_b": region_b,
                    "phash_distance": distance,
                    "n_candidate_pairs": len(subset),
                    "n_unique_images": len(unique_images(subset)),
                    "n_cross_partition_pairs": n_cross,
                    "n_cross_patient_pairs": int(
                        subset["cross_patient"].sum()
                    ),
                    "n_label_conflict_pairs": int(
                        subset["label_conflict"].sum()
                    ),
                    "n_possible_pairs": possible,
                    "candidates_per_million_possible": (
                        rate_per_million(len(subset), possible)
                    ),
                    "n_possible_cross_partition_pairs": (
                        cross_partition_possible
                    ),
                    "cross_partition_candidates_per_million": (
                        rate_per_million(
                            n_cross,
                            cross_partition_possible,
                        )
                    ),
                }
            )

    return pd.DataFrame(records)


def main():
    require(
        not OUTPUT_DIR.exists(),
        f"La carpeta ya existe:\n{OUTPUT_DIR}\n"
        "No se sobrescribirá. Consérvala o renómbrala "
        "antes de repetir la ejecución.",
    )

    images, pairs = load_data()

    by_region = region_summary(images, pairs)
    by_region_pair_distance = region_pair_summary(images, pairs)

    require(
        by_region_pair_distance["n_candidate_pairs"].sum()
        == len(pairs),
        "Los recuentos regionales no concuerdan con el total.",
    )

    matrix = pd.crosstab(
        pairs["region_1"],
        pairs["region_2"],
    ).reindex(
        index=sorted(images["region"].unique()),
        columns=sorted(images["region"].unique()),
        fill_value=0,
    )

    OUTPUT_DIR.mkdir(parents=True)

    by_region.to_csv(
        OUTPUT_DIR / "candidates_by_region.csv",
        index=False,
        encoding="utf-8-sig",
    )

    by_region_pair_distance.to_csv(
        OUTPUT_DIR / "candidates_by_region_pair_distance.csv",
        index=False,
        encoding="utf-8-sig",
    )

    matrix.to_csv(
        OUTPUT_DIR / "candidate_region_pair_matrix.csv",
        encoding="utf-8-sig",
    )

    pairs.to_csv(
        OUTPUT_DIR / "candidate_pairs_with_region_groups.csv",
        index=False,
        encoding="utf-8-sig",
    )

    metadata = {
        "created_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "n_images": len(images),
        "n_nonexact_candidate_pairs": len(pairs),
        "distances": DISTANCES,
        "scope": (
            "Nonidentical-file candidate pairs from point27; "
            "not visually confirmed duplicates"
        ),
        "denominators": {
            "same_region": "n * (n - 1) / 2",
            "different_regions": "n_a * n_b",
            "cross_partition": (
                "All possible pairs minus possible pairs "
                "within the same partition"
            ),
            "image_percentage": (
                "Unique images from the region participating "
                "in candidates / all images from that region"
            ),
        },
        "notes": [
            "Per-million rates are candidate frequencies, "
            "not diagnostic false-positive rates.",
            "Candidate pairs involving two different regions "
            "are counted once for each region in the regional table.",
            "Region-pair tables count every pair exactly once.",
            "The matrix is upper triangular, not symmetric.",
            "Distance-specific rates use the same denominator; "
            "sum them to obtain the rate for distance <= 4.",
            "Possible-pair denominators include exact-file pairs; "
            "candidate numerators exclude them.",
            "No exclusions or partition changes were applied.",
        ],
    }

    with (OUTPUT_DIR / "run_metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print(f"Imágenes: {len(images)}")
    print(f"Pares candidatos no exactos: {len(pairs)}")

    print(
        "\nCandidatos por región, ordenados por frecuencia "
        "entre pares posibles de la misma región:"
    )

    columns = [
        "region",
        "n_images",
        "n_same_region_candidate_pairs",
        "n_unique_images_in_candidates",
        "pct_images_in_candidates",
        "same_region_candidates_per_million_possible",
        "n_same_region_distance_0",
        "n_same_region_distance_2",
        "n_same_region_distance_4",
    ]

    ordered = by_region.sort_values(
        "same_region_candidates_per_million_possible",
        ascending=False,
    )

    print(
        ordered[columns].to_string(
            index=False,
            float_format=lambda value: f"{value:.3f}",
        )
    )

    print("\nCandidatos entre particiones por región:")

    print(
        by_region[
            [
                "region",
                "n_cross_partition_candidate_pairs",
                "n_unique_images_in_cross_partition_candidates",
                "pct_images_in_cross_partition_candidates",
            ]
        ].to_string(
            index=False,
            float_format=lambda value: f"{value:.3f}",
        )
    )

    print("\nMatriz de combinaciones regionales:")
    print(matrix.to_string())

    print(f"\nResultados guardados en:\n{OUTPUT_DIR}")
    print("\nNo se han modificado imágenes ni particiones.")


if __name__ == "__main__":
    main()