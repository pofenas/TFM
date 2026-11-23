"""
Punto 26: duplicados exactos por contenido de archivo.

Ámbito: imágenes incluidas en splits_v3_filtered.

Calcula MD5 y SHA-256 y confirma los grupos candidatos
mediante comparación directa de bytes.

No abre las imágenes con Pillow, no elimina archivos
y no modifica las particiones.
"""

from datetime import datetime
from itertools import combinations
from pathlib import Path
import hashlib
import json
import platform

import pandas as pd

from summarize_image_geometry import (
    ROOT,
    prepare_data,
    sha256_file,
)


IMAGE_ROOT = ROOT / "Data" / "MURA-v1.1_files"
OUTPUT_DIR = ROOT / "Results" / "T6_image_audit" / "point26"

CHUNK_SIZE = 1024 * 1024

PARTITIONS = [
    "train_internal",
    "val_internal",
    "test_final",
]

GROUP_COLUMNS = [
    "duplicate_group",
    "sha256",
    "md5",
    "file_size_bytes",
    "n_images",
    "n_redundant_copies",
    "n_partitions",
    "partitions",
    "n_patients",
    "n_studies",
    "n_regions",
    "n_labels",
    "cross_partition",
    "cross_patient",
    "cross_study",
    "label_conflict",
    "byte_comparison_confirmed",
]

PAIR_COLUMNS = [
    "partition_a",
    "partition_b",
    "n_shared_duplicate_groups",
    "n_images_a",
    "n_images_b",
    "n_matching_image_pairs",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def locate_image(image_key):
    candidates = [
        IMAGE_ROOT / image_key,
        IMAGE_ROOT / "MURA-v1.1" / image_key,
    ]

    existing = [
        path.resolve()
        for path in candidates
        if path.is_file()
    ]

    existing = list(dict.fromkeys(existing))

    require(
        len(existing) == 1,
        f"No se ha encontrado una ruta única para {image_key}.\n"
        f"Candidatas: {[str(path) for path in candidates]}\n"
        "Revisa IMAGE_ROOT antes de continuar.",
    )

    return existing[0]


def hash_file(path):
    before = path.stat()

    md5 = hashlib.md5()
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(CHUNK_SIZE), b""):
            md5.update(chunk)
            sha256.update(chunk)

    after = path.stat()

    require(
        before.st_size == after.st_size
        and before.st_mtime_ns == after.st_mtime_ns,
        f"El archivo cambió durante la lectura: {path}",
    )

    return before.st_size, md5.hexdigest(), sha256.hexdigest()


def same_bytes(path_a, path_b):
    with path_a.open("rb") as file_a, path_b.open("rb") as file_b:
        while True:
            chunk_a = file_a.read(CHUNK_SIZE)
            chunk_b = file_b.read(CHUNK_SIZE)

            if chunk_a != chunk_b:
                return False

            if not chunk_a:
                return True


def build_duplicate_groups(data):
    duplicated = data["sha256"].duplicated(keep=False)

    candidates = data.loc[duplicated].sort_values(
        ["sha256", "image_key"]
    )

    summaries = []
    members = []

    for number, (digest, group) in enumerate(
        candidates.groupby("sha256", sort=True),
        start=1,
    ):
        group_id = f"EXACT_{number:05d}"

        require(
            group["file_size_bytes"].nunique() == 1
            and group["md5"].nunique() == 1,
            f"Inconsistencia de tamaño o MD5 en {group_id}.",
        )

        paths = group["resolved_path"].tolist()
        reference = Path(paths[0])

        for other_path in paths[1:]:
            require(
                same_bytes(reference, Path(other_path)),
                f"La comparación de bytes ha fallado en {group_id}.",
            )

        n_partitions = group["partition"].nunique()
        n_patients = group["patient_id"].nunique()
        n_studies = group["study_key"].nunique()
        n_labels = group["label"].nunique()

        summary = {
            "duplicate_group": group_id,
            "sha256": digest,
            "md5": group["md5"].iloc[0],
            "file_size_bytes": int(
                group["file_size_bytes"].iloc[0]
            ),
            "n_images": len(group),
            "n_redundant_copies": len(group) - 1,
            "n_partitions": n_partitions,
            "partitions": "|".join(
                partition
                for partition in PARTITIONS
                if partition in set(group["partition"])
            ),
            "n_patients": n_patients,
            "n_studies": n_studies,
            "n_regions": group["region"].nunique(),
            "n_labels": n_labels,
            "cross_partition": n_partitions > 1,
            "cross_patient": n_patients > 1,
            "cross_study": n_studies > 1,
            "label_conflict": n_labels > 1,
            "byte_comparison_confirmed": True,
        }

        summaries.append(summary)

        group_members = group.copy()
        group_members.insert(0, "duplicate_group", group_id)
        members.append(group_members)

    groups = pd.DataFrame(summaries, columns=GROUP_COLUMNS)

    if members:
        member_table = pd.concat(members, ignore_index=True)
    else:
        member_table = data.iloc[:0].copy()
        member_table.insert(
            0, "duplicate_group", pd.Series(dtype=str)
        )

    return groups, member_table


def partition_pair_summary(members):
    records = []

    for partition_a, partition_b in combinations(PARTITIONS, 2):
        shared_groups = 0
        images_a = 0
        images_b = 0
        matching_pairs = 0

        for _, group in members.groupby("duplicate_group"):
            count_a = int(
                group["partition"].eq(partition_a).sum()
            )
            count_b = int(
                group["partition"].eq(partition_b).sum()
            )

            if count_a and count_b:
                shared_groups += 1
                images_a += count_a
                images_b += count_b
                matching_pairs += count_a * count_b

        records.append(
            {
                "partition_a": partition_a,
                "partition_b": partition_b,
                "n_shared_duplicate_groups": shared_groups,
                "n_images_a": images_a,
                "n_images_b": images_b,
                "n_matching_image_pairs": matching_pairs,
            }
        )

    return pd.DataFrame(records, columns=PAIR_COLUMNS)


def main():
    require(
        not OUTPUT_DIR.exists(),
        f"La carpeta de salida ya existe:\n{OUTPUT_DIR}\n"
        "No se sobrescribirá. Conserva o renombra los "
        "resultados anteriores antes de repetir la ejecución.",
    )

    data, input_paths = prepare_data()
    data = data.sort_values("image_key").reset_index(drop=True)

    require(
        IMAGE_ROOT.is_dir(),
        f"No existe la carpeta de imágenes: {IMAGE_ROOT}",
    )

    print(f"Imágenes seleccionadas: {len(data)}", flush=True)
    print("Comprobando rutas...", flush=True)

    data["resolved_path"] = [
        str(locate_image(key))
        for key in data["image_key"]
    ]

    require(
        data["resolved_path"].nunique() == len(data),
        "Varias entradas apuntan al mismo archivo físico.",
    )

    results = []

    print("Calculando MD5 y SHA-256...", flush=True)

    for position, path in enumerate(
        data["resolved_path"],
        start=1,
    ):
        results.append(hash_file(Path(path)))

        if position % 2000 == 0 or position == len(data):
            print(
                f"  Procesadas {position}/{len(data)}",
                flush=True,
            )

    data[
        ["file_size_bytes", "md5", "sha256"]
    ] = pd.DataFrame(results, index=data.index)

    print(
        "Agrupando candidatos y comparando sus bytes...",
        flush=True,
    )

    groups, members = build_duplicate_groups(data)

    group_lookup = dict(
        zip(members["image_key"], members["duplicate_group"])
    )

    data["duplicate_group"] = (
        data["image_key"].map(group_lookup).fillna("")
    )

    cross_partition_groups = groups.loc[
        groups["cross_partition"].eq(True)
    ].copy()

    cross_partition_members = members.loc[
        members["duplicate_group"].isin(
            cross_partition_groups["duplicate_group"]
        )
    ].copy()

    conflicting_groups = groups.loc[
        groups["label_conflict"].eq(True)
    ].copy()

    conflicting_members = members.loc[
        members["duplicate_group"].isin(
            conflicting_groups["duplicate_group"]
        )
    ].copy()

    partition_pairs = partition_pair_summary(members)

    partition_records = []

    for partition in PARTITIONS:
        subset = data.loc[data["partition"].eq(partition)]
        duplicated_subset = members.loc[
            members["partition"].eq(partition)
        ]

        partition_records.append(
            {
                "partition": partition,
                "n_images": len(subset),
                "n_images_in_duplicate_groups": len(
                    duplicated_subset
                ),
                "n_duplicate_groups_present": (
                    duplicated_subset["duplicate_group"].nunique()
                ),
                "n_images_in_cross_partition_groups": int(
                    cross_partition_members["partition"]
                    .eq(partition).sum()
                ),
            }
        )

    partition_summary = pd.DataFrame(partition_records)

    summary = {
        "n_images": len(data),
        "n_unique_sha256": data["sha256"].nunique(),
        "n_duplicate_groups": len(groups),
        "n_images_in_duplicate_groups": len(members),
        "n_redundant_copies": int(
            groups["n_redundant_copies"].sum()
        ),
        "n_cross_partition_groups": len(
            cross_partition_groups
        ),
        "n_cross_patient_groups": int(
            groups["cross_patient"].sum()
        ),
        "n_cross_study_groups": int(
            groups["cross_study"].sum()
        ),
        "n_label_conflict_groups": len(conflicting_groups),
    }

    OUTPUT_DIR.mkdir(parents=True)

    tables = {
        "image_file_hashes.csv": data,
        "exact_duplicate_groups.csv": groups,
        "exact_duplicate_members.csv": members,
        "cross_partition_groups.csv": cross_partition_groups,
        "cross_partition_members.csv": cross_partition_members,
        "label_conflict_groups.csv": conflicting_groups,
        "label_conflict_members.csv": conflicting_members,
        "partition_pair_summary.csv": partition_pairs,
        "partition_summary.csv": partition_summary,
        "audit_summary.csv": pd.DataFrame([summary]),
    }

    for filename, table in tables.items():
        table.to_csv(
            OUTPUT_DIR / filename,
            index=False,
            encoding="utf-8-sig",
        )

    metadata = {
        "created_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "python_version": platform.python_version(),
        "scope": (
            "39993 images included in splits_v3_filtered; "
            "the 12 previously excluded images are not audited here"
        ),
        "image_root": str(IMAGE_ROOT),
        "method": (
            "MD5 and SHA-256 of complete file bytes; "
            "SHA-256 candidate groups checked by direct "
            "byte comparison against a reference member"
        ),
        "summary": summary,
        "definitions": {
            "n_images_in_duplicate_groups": (
                "All members of groups containing at least two files"
            ),
            "n_redundant_copies": (
                "Sum of group size minus one; descriptive count, "
                "not a deletion recommendation"
            ),
            "n_matching_image_pairs": (
                "Sum of count_a * count_b within shared groups"
            ),
        },
        "limitations": [
            "Files identical at pixel level but encoded differently "
            "are not detected by this method.",
            "Near-duplicates and transformed images are not assessed.",
            "No automatic exclusions or partition changes are made.",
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

    print("\nRESUMEN DE DUPLICADOS EXACTOS")
    print(pd.DataFrame([summary]).T.to_string(header=False))

    print("\nResumen por partición:")
    print(partition_summary.to_string(index=False))

    print("\nDuplicados entre pares de particiones:")
    print(partition_pairs.to_string(index=False))

    print(f"\nResultados guardados en:\n{OUTPUT_DIR}")
    print("\nNo se han eliminado imágenes ni modificado particiones.")


if __name__ == "__main__":
    main()