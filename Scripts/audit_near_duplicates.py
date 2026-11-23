"""
Punto 27: candidatos a casi-duplicados mediante hashes perceptuales.

- pHash de 64 bits.
- Búsqueda completa de pares con distancia de Hamming <= 4.
- dHash como métrica complementaria, sin filtrar candidatos.
- Comparación con los SHA-256 del punto 26.
- Sin exclusiones automáticas.

La búsqueda utiliza un árbol BK sobre hashes únicos.
No compara exhaustivamente todos los pares de imágenes.
"""

from datetime import datetime
from pathlib import Path
import csv
import json
import platform

import pandas as pd
import PIL
from PIL import Image, ImageOps
import imagehash

from summarize_image_geometry import (
    ROOT,
    prepare_data,
    sha256_file,
)

from audit_exact_duplicates import locate_image


OUTPUT_DIR = ROOT / "Results" / "T6_image_audit" / "point27"

EXACT_HASHES_PATH = (
    ROOT / "Results" / "T6_image_audit"
    / "point26" / "image_file_hashes.csv"
)

HASH_SIZE = 8
MAX_PHASH_DISTANCE = 4

PAIR_COLUMNS = [
    "image_key_a",
    "image_key_b",
    "image_path_a",
    "image_path_b",
    "partition_a",
    "partition_b",
    "patient_id_a",
    "patient_id_b",
    "study_key_a",
    "study_key_b",
    "region_a",
    "region_b",
    "label_a",
    "label_b",
    "phash_distance",
    "dhash_distance",
    "same_file_sha256",
    "cross_partition",
    "cross_patient",
    "cross_study",
    "cross_region",
    "label_conflict",
    "review_status",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def hamming(value_a, value_b):
    return (value_a ^ value_b).bit_count()


class BKTree:
    def __init__(self):
        self.root = None

    def add(self, value):
        if self.root is None:
            self.root = [value, {}]
            return

        node = self.root

        while True:
            distance = hamming(value, node[0])

            if distance == 0:
                return

            children = node[1]

            if distance in children:
                node = children[distance]
            else:
                children[distance] = [value, {}]
                return

    def query(self, value, radius):
        if self.root is None:
            return []

        matches = []
        stack = [self.root]

        while stack:
            node_value, children = stack.pop()
            distance = hamming(value, node_value)

            if distance <= radius:
                matches.append((node_value, distance))

            lower = distance - radius
            upper = distance + radius

            for edge, child in children.items():
                if lower <= edge <= upper:
                    stack.append(child)

        return matches


def load_data():
    data, input_paths = prepare_data()

    require(
        EXACT_HASHES_PATH.exists(),
        f"No se encuentra el resultado del punto 26:\n"
        f"{EXACT_HASHES_PATH}",
    )

    exact = pd.read_csv(
        EXACT_HASHES_PATH,
        dtype=str,
        keep_default_na=False,
    )

    required = {"image_key", "sha256", "file_size_bytes"}

    require(
        required.issubset(exact.columns),
        "El CSV del punto 26 no contiene las columnas necesarias.",
    )

    require(
        not exact["image_key"].duplicated().any(),
        "Hay claves de imagen repetidas en el resultado del punto 26.",
    )

    require(
        set(data["image_key"]) == set(exact["image_key"]),
        "Las imágenes actuales no coinciden con las del punto 26. "
        "No se mezclarán versiones distintas de las particiones.",
    )

    data = data.merge(
        exact[["image_key", "sha256", "file_size_bytes"]],
        on="image_key",
        validate="one_to_one",
    )

    require(
        data["sha256"].str.fullmatch(r"[0-9a-f]{64}").all(),
        "Hay valores SHA-256 no válidos.",
    )

    data = data.sort_values("image_key").reset_index(drop=True)

    return data, [*input_paths, EXACT_HASHES_PATH]


def calculate_hashes(data):
    phashes = []
    dhashes = []

    for number, row in enumerate(
        data.itertuples(index=False),
        start=1,
    ):
        path = locate_image(row.image_key)

        # Garantiza que se usan los mismos archivos que en el punto 26.
        require(
            path.stat().st_size == int(row.file_size_bytes)
            and sha256_file(path) == row.sha256,
            f"El archivo ha cambiado desde el punto 26:\n{path}",
        )

        try:
            with Image.open(path) as image:
                gray = ImageOps.exif_transpose(image).convert("L")

                require(
                    gray.getextrema()[0] != gray.getextrema()[1],
                    f"Imagen de intensidad constante: {path}. "
                    "Requiere revisión antes de continuar.",
                )

                phashes.append(
                    str(
                        imagehash.phash(
                            gray,
                            hash_size=HASH_SIZE,
                            highfreq_factor=4,
                        )
                    )
                )

                dhashes.append(
                    str(
                        imagehash.dhash(
                            gray,
                            hash_size=HASH_SIZE,
                        )
                    )
                )

        except Exception as error:
            raise RuntimeError(
                f"No se pudieron calcular los hashes de:\n{path}"
            ) from error

        if number % 2000 == 0 or number == len(data):
            print(
                f"  Hashes: {number}/{len(data)}",
                flush=True,
            )

    data = data.copy()
    data["phash"] = phashes
    data["dhash"] = dhashes

    return data


def make_pair(row_a, row_b, distance):
    same_file = row_a["sha256"] == row_b["sha256"]

    pair = {}

    for column in [
        "image_key",
        "image_path",
        "partition",
        "patient_id",
        "study_key",
        "region",
        "label",
    ]:
        pair[f"{column}_a"] = row_a[column]
        pair[f"{column}_b"] = row_b[column]

    pair.update(
        {
            "phash_distance": distance,
            "dhash_distance": hamming(
                int(row_a["dhash"], 16),
                int(row_b["dhash"], 16),
            ),
            "same_file_sha256": same_file,
            "cross_partition": (
                row_a["partition"] != row_b["partition"]
            ),
            "cross_patient": (
                row_a["patient_id"] != row_b["patient_id"]
            ),
            "cross_study": (
                row_a["study_key"] != row_b["study_key"]
            ),
            "cross_region": (
                row_a["region"] != row_b["region"]
            ),
            "label_conflict": (
                row_a["label"] != row_b["label"]
            ),
            "review_status": (
                "exact_file_confirmed_point26"
                if same_file
                else "pending_visual_review"
            ),
        }
    )

    return pair


def find_pairs(data):
    tree = BKTree()
    members_by_hash = {}

    all_path = OUTPUT_DIR / "candidate_pairs_all.csv"
    review_path = OUTPUT_DIR / "candidate_pairs_for_review.csv"
    cross_path = OUTPUT_DIR / "cross_partition_for_review.csv"

    counts = {
        "n_images": len(data),
        "n_candidate_pairs_all": 0,
        "n_exact_file_pairs": 0,
        "n_nonexact_candidate_pairs": 0,
        "n_cross_partition_nonexact_pairs": 0,
        "n_cross_patient_nonexact_pairs": 0,
        "n_label_conflict_nonexact_pairs": 0,
    }

    breakdown = {}

    with (
        all_path.open("w", newline="", encoding="utf-8-sig") as all_file,
        review_path.open("w", newline="", encoding="utf-8-sig") as review_file,
        cross_path.open("w", newline="", encoding="utf-8-sig") as cross_file,
    ):
        all_writer = csv.DictWriter(
            all_file, fieldnames=PAIR_COLUMNS
        )
        review_writer = csv.DictWriter(
            review_file, fieldnames=PAIR_COLUMNS
        )
        cross_writer = csv.DictWriter(
            cross_file, fieldnames=PAIR_COLUMNS
        )

        for writer in [all_writer, review_writer, cross_writer]:
            writer.writeheader()

        for number, current in enumerate(
            data.to_dict("records"),
            start=1,
        ):
            value = int(current["phash"], 16)

            for matched_hash, distance in tree.query(
                value, MAX_PHASH_DISTANCE
            ):
                for previous in members_by_hash[matched_hash]:
                    pair = make_pair(
                        previous, current, distance
                    )

                    all_writer.writerow(pair)
                    counts["n_candidate_pairs_all"] += 1

                    if pair["same_file_sha256"]:
                        counts["n_exact_file_pairs"] += 1
                        continue

                    review_writer.writerow(pair)
                    counts["n_nonexact_candidate_pairs"] += 1

                    if pair["cross_partition"]:
                        cross_writer.writerow(pair)
                        counts[
                            "n_cross_partition_nonexact_pairs"
                        ] += 1

                    if pair["cross_patient"]:
                        counts[
                            "n_cross_patient_nonexact_pairs"
                        ] += 1

                    if pair["label_conflict"]:
                        counts[
                            "n_label_conflict_nonexact_pairs"
                        ] += 1

                    part_a, part_b = sorted(
                        [
                            pair["partition_a"],
                            pair["partition_b"],
                        ]
                    )

                    key = (part_a, part_b, distance)
                    breakdown[key] = breakdown.get(key, 0) + 1

            if value not in members_by_hash:
                tree.add(value)
                members_by_hash[value] = []

            members_by_hash[value].append(current)

            if number % 2000 == 0 or number == len(data):
                print(
                    f"  Búsqueda: {number}/{len(data)}; "
                    f"pares candidatos: "
                    f"{counts['n_candidate_pairs_all']}",
                    flush=True,
                )

    counts["n_unique_phashes"] = len(members_by_hash)

    breakdown_rows = [
        {
            "partition_a": key[0],
            "partition_b": key[1],
            "phash_distance": key[2],
            "n_nonexact_candidate_pairs": value,
        }
        for key, value in sorted(breakdown.items())
    ]

    breakdown_table = pd.DataFrame(
        breakdown_rows,
        columns=[
            "partition_a",
            "partition_b",
            "phash_distance",
            "n_nonexact_candidate_pairs",
        ],
    )

    breakdown_table.to_csv(
        OUTPUT_DIR / "candidate_summary_by_partition_distance.csv",
        index=False,
        encoding="utf-8-sig",
    )

    return counts, breakdown_table


def main():
    require(
        not OUTPUT_DIR.exists(),
        f"La carpeta ya existe:\n{OUTPUT_DIR}\n"
        "Conserva o renombra los resultados anteriores "
        "antes de repetir la ejecución.",
    )

    data, input_paths = load_data()

    print(f"Imágenes seleccionadas: {len(data)}", flush=True)
    print(
        "Verificando archivos y calculando pHash/dHash...",
        flush=True,
    )

    data = calculate_hashes(data)

    OUTPUT_DIR.mkdir(parents=True)

    data.to_csv(
        OUTPUT_DIR / "image_perceptual_hashes.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print(
        "\nBuscando todos los pares dentro del radio definido...",
        flush=True,
    )

    counts, breakdown = find_pairs(data)

    pd.DataFrame([counts]).to_csv(
        OUTPUT_DIR / "audit_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    exact_counts = data.groupby("sha256").size()
    expected_exact_pairs = int(
        sum(int(n) * (int(n) - 1) // 2 for n in exact_counts)
    )

    require(
        counts["n_exact_file_pairs"] == expected_exact_pairs,
        "No se han recuperado todos los pares exactos del punto 26. "
        "La ejecución no debe darse por validada.",
    )

    metadata = {
        "created_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "status": "completed",
        "python_version": platform.python_version(),
        "pillow_version": PIL.__version__,
        "imagehash_version": getattr(
            imagehash, "__version__", "unknown"
        ),
        "scope": "Filtered analysis images; no exclusions applied",
        "hash_method": "ImageHash pHash",
        "hash_size": HASH_SIZE,
        "hash_bits": HASH_SIZE * HASH_SIZE,
        "highfreq_factor": 4,
        "max_hamming_distance": MAX_PHASH_DISTANCE,
        "threshold_status": (
            "Exploratory screening threshold; not a validated "
            "duplicate classification rule"
        ),
        "preprocessing": (
            "EXIF transpose followed by conversion to L; "
            "no autocontrast or additional normalization"
        ),
        "search": (
            "BK tree over all regions and partitions; all pairs "
            "within the specified radius, without a top-k limit"
        ),
        "secondary_hash": (
            "dHash 64 bits; recorded but not used to filter pairs"
        ),
        "source_files_verified_against_point26": True,
        "expected_exact_file_pairs": expected_exact_pairs,
        "summary": counts,
        "limitations": [
            "Candidates require visual review.",
            "Identical perceptual hashes do not prove duplication.",
            "Different encodings with identical rendered content "
            "may appear among nonexact-file candidates.",
            "No systematic rotation, reflection, inversion "
            "or cropping search was performed.",
            "Duplicates beyond the selected radius may be missed.",
            "No images or patients were removed or reassigned.",
        ],
        "input_sha256": {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in input_paths
        },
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

    print("\nRESUMEN DE CANDIDATOS")
    print(pd.DataFrame([counts]).T.to_string(header=False))

    print(
        "\nPares no idénticos como archivo, "
        "por particiones y distancia:"
    )
    print(breakdown.to_string(index=False))

    print(
        "\nControl del punto 26: "
        f"{counts['n_exact_file_pairs']}/"
        f"{expected_exact_pairs} pares exactos recuperados."
    )

    print(f"\nResultados guardados en:\n{OUTPUT_DIR}")
    print(
        "\nNo se han eliminado imágenes "
        "ni modificado particiones."
    )


if __name__ == "__main__":
    main()