"""
Resuelve los duplicados perceptuales confirmados del punto 27.

Primera ejecución:
    python3 resolve_perceptual_duplicates.py

Aplicación tras revisar perceptual_duplicate_resolution.csv:
    python3 resolve_perceptual_duplicates.py --apply
"""

from pathlib import Path
from datetime import datetime
import argparse
import json

import pandas as pd


ROOT = Path.cwd().resolve().parent

AUDIT_DIR = ROOT / "Results" / "T6_image_audit" / "point27"
DUPLICATES_PATH = (
    AUDIT_DIR / "visual_review_summary" / "duplicate_pairs.csv"
)

OUTPUT_DIR = AUDIT_DIR / "perceptual_duplicate_resolution"
DECISIONS_PATH = (
    OUTPUT_DIR / "perceptual_duplicate_resolution.csv"
)

SOURCE_SPLITS = ROOT / "Data" / "splits_v4_deduplicated"
TARGET_SPLITS = (
    ROOT / "Data" / "splits_v5_perceptual_deduplicated"
)

PARTITIONS = [
    "train_internal",
    "val_internal",
    "test_final",
]

VALID_TREATMENTS = {
    "remove_redundant_copy",
    "exclude_study",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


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
        "same_label",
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


def build_proposals(duplicates):
    records = []

    for row in duplicates.to_dict("records"):
        same_study = row["same_study"] == "True"

        if same_study:
            keep, remove = sorted(
                [
                    row["image_path_a"],
                    row["image_path_b"],
                ]
            )

            records.append(
                {
                    "pair_id": row["pair_id"],
                    "treatment": "remove_redundant_copy",
                    "study_key": row["study_key_a"],
                    "keep_image_path": keep,
                    "remove_image_path": remove,
                    "exclude_study_keys": "",
                    "reason": (
                        "Visually duplicated image within "
                        "the same study; one redundant copy "
                        "is removed and all distinct "
                        "projections are retained"
                    ),
                    "approved": "no",
                    "notes": "",
                }
            )

        else:
            records.append(
                {
                    "pair_id": row["pair_id"],
                    "treatment": "exclude_both_studies",
                    "study_key": "",
                    "keep_image_path": "",
                    "remove_image_path": "",
                    "exclude_study_keys": (
                        f"{row['study_key_a']}"
                        f"|{row['study_key_b']}"
                    ),
                    "reason": (
                        "The same radiographic image is "
                        "attributed to two different patients "
                        "and studies; both studies are excluded "
                        "because patient attribution is unreliable"
                    ),
                    "approved": "no",
                    "notes": "",
                }
            )

    return pd.DataFrame(records)


def validate_decisions(decisions, duplicates):
    require(
        set(decisions["pair_id"])
        == set(duplicates["pair_id"])
        and len(decisions) == len(duplicates),
        "Faltan pares o hay pares repetidos en decisions.",
    )

    duplicates_index = duplicates.set_index("pair_id")

    for row in decisions.to_dict("records"):
        original = duplicates_index.loc[row["pair_id"]]

        require(
            row["treatment"] in VALID_TREATMENTS
            or row["treatment"] == "exclude_both_studies",
            f"Tratamiento no válido en {row['pair_id']}.",
        )

        require(
            str(row["approved"]).strip().lower() == "yes",
            f"Falta approved=yes en {row['pair_id']}.",
        )

        if row["treatment"] == "remove_redundant_copy":
            require(
                original["same_study"] == "True",
                f"{row['pair_id']} no es un duplicado "
                "dentro del mismo estudio.",
            )

            require(
                {
                    row["keep_image_path"],
                    row["remove_image_path"],
                }
                == {
                    original["image_path_a"],
                    original["image_path_b"],
                },
                f"Imágenes incorrectas en {row['pair_id']}.",
            )

        elif row["treatment"] == "exclude_study":
            require(
                original["same_study"] == "True",
                f"{row['pair_id']} no permite excluir "
                "un único estudio.",
            )

            require(
                row["exclude_study_keys"]
                == original["study_key_a"],
                f"Estudio incorrecto en {row['pair_id']}.",
            )

        elif row["treatment"] == "exclude_both_studies":
            require(
                original["same_study"] == "False",
                f"{row['pair_id']} no requiere excluir "
                "dos estudios.",
            )

            expected = (
                f"{original['study_key_a']}"
                f"|{original['study_key_b']}"
            )

            require(
                row["exclude_study_keys"] == expected,
                f"Estudios incorrectos en {row['pair_id']}.",
            )

    return decisions


def apply_decisions(decisions, duplicates):
    require(
        not TARGET_SPLITS.exists(),
        f"Ya existe:\n{TARGET_SPLITS}\n"
        "No se sobrescribirá.",
    )

    removed_paths = set()
    excluded_studies = set()

    for row in decisions.to_dict("records"):
        if row["treatment"] == "remove_redundant_copy":
            removed_paths.add(row["remove_image_path"])

        elif row["treatment"] == "exclude_study":
            excluded_studies.add(row["exclude_study_keys"])

        elif row["treatment"] == "exclude_both_studies":
            original = duplicates.set_index(
                "pair_id"
            ).loc[row["pair_id"]]

            excluded_studies.update(
                [
                    original["study_key_a"],
                    original["study_key_b"],
                ]
            )

    
    tables = {}
    original_counts = {}

    for partition in PARTITIONS:
        source = SOURCE_SPLITS / f"{partition}_images.csv"
        table = read_csv(source)

        original_counts[partition] = len(table)

        tables[partition] = table.loc[
            ~table["image_path"].isin(removed_paths)
            & ~table["study_key"].isin(excluded_studies)
        ].copy()

    retained = pd.concat(
        tables.values(), ignore_index=True
    )

    # Verifica cada par original.
    duplicates_index = duplicates.set_index("pair_id")
    decisions_index = decisions.set_index("pair_id")

    for pair_id in duplicates_index.index:
        original = duplicates_index.loc[pair_id]
        decision = decisions_index.loc[pair_id]

        path_a = original["image_path_a"]
        path_b = original["image_path_b"]

        a_retained = path_a in set(
            retained["image_path"]
        )
        b_retained = path_b in set(
            retained["image_path"]
        )

        if decision["treatment"] == "remove_redundant_copy":
            require(
                a_retained != b_retained,
                f"El par {pair_id} no se ha resuelto "
                "correctamente.",
            )

        else:
            require(
                not a_retained and not b_retained,
                f"El par {pair_id} sigue presente.",
            )

    # Verifica que los estudios conservados no pierden
    # imágenes distintas de las copias redundantes retiradas.
    original_all = pd.concat(
        [
            read_csv(SOURCE_SPLITS / f"{partition}_images.csv")
            for partition in PARTITIONS
        ],
        ignore_index=True,
    )

    for study in original_all["study_key"].unique():
        if study in excluded_studies:
            continue

        before = set(
            original_all.loc[
                original_all["study_key"].eq(study),
                "image_path",
            ]
        )

        after = set(
            retained.loc[
                retained["study_key"].eq(study),
                "image_path",
            ]
        )

        require(
            before - after == removed_paths & before,
            f"El estudio {study} ha perdido imágenes "
            "no autorizadas.",
        )

    # Comprueba que no quedan pares duplicados revisados.
    for row in duplicates.to_dict("records"):
        pair_id = row["pair_id"]
        decision = decisions_index.loc[pair_id]

        if decision["treatment"] == "remove_redundant_copy":
            continue

        paths = {
            row["image_path_a"],
            row["image_path_b"],
        }

        require(
            not paths.intersection(set(retained["image_path"])),
            f"El par {pair_id} sigue presente.",
        )

    # Escribe los nuevos listados.
    TARGET_SPLITS.mkdir(parents=True)

    for partition in PARTITIONS:
        tables[partition].to_csv(
            TARGET_SPLITS / f"{partition}_images.csv",
            index=False,
            encoding="utf-8-sig",
        )

    removed_images = original_all.loc[
        original_all["image_path"].isin(removed_paths)
    ].copy()

    removed_images.to_csv(
        OUTPUT_DIR / "removed_redundant_images.csv",
        index=False,
        encoding="utf-8-sig",
    )

    excluded_images = original_all.loc[
        original_all["study_key"].isin(excluded_studies)
    ].copy()

    excluded_images.to_csv(
        OUTPUT_DIR / "excluded_study_images.csv",
        index=False,
        encoding="utf-8-sig",
    )

    impact_records = []

    for partition in PARTITIONS:
        before = original_all.loc[
            original_all["partition"].eq(partition)
        ]
        after = retained.loc[
            retained["partition"].eq(partition)
        ]

        impact_records.append(
            {
                "partition": partition,
                "images_before": len(before),
                "images_removed": len(before) - len(after),
                "images_after": len(after),
                "studies_before": before[
                    "study_key"
                ].nunique(),
                "studies_after": after[
                    "study_key"
                ].nunique(),
                "patients_before": before[
                    "patient_id"
                ].nunique(),
                "patients_after": after[
                    "patient_id"
                ].nunique(),
            }
        )

    impact = pd.DataFrame(impact_records)

    impact.to_csv(
        OUTPUT_DIR / "final_impact.csv", index=False
    )

    manifest = {
        "created_at": datetime.now().astimezone().isoformat(),
        "status": "completed",
        "source_splits": str(SOURCE_SPLITS),
        "target_splits": str(TARGET_SPLITS),
        "n_duplicate_pairs_resolved": len(decisions),
        "n_redundant_images_removed": len(removed_paths),
        "n_studies_excluded": len(excluded_studies),
        "n_images_in_excluded_studies": len(excluded_images),
        "n_images_removed_total": len(removed_paths)
        + len(excluded_images),
        "n_retained_images": len(retained),
        "decisions_sha256": None,
        "notes": [
            "Original images and splits_v4_deduplicated "
            "remain unchanged.",
            "Same-study duplicates: one redundant copy removed; "
            "all distinct projections retained.",
            "Cross-patient duplicate: both studies excluded "
            "because patient attribution is unreliable.",
        ],
    }

    for path in [
        OUTPUT_DIR / "closure_perceptual_duplicates.json",
        TARGET_SPLITS / "perceptual_deduplication_manifest.json",
    ]:
        with path.open("w", encoding="utf-8") as file:
            json.dump(
                manifest, file, ensure_ascii=False, indent=2
            )

    print("\nIMPACTO FINAL")
    print(impact.to_string(index=False))

    print(f"\nCopias redundantes eliminadas: {len(removed_paths)}")
    print(f"Estudios excluidos: {len(excluded_studies)}")
    print(
        f"Imágenes en estudios excluidos: "
        f"{len(excluded_images)}"
    )
    print(f"Imágenes conservadas: {len(retained)}")
    print(f"\nNuevos listados:\n{TARGET_SPLITS}")
    print(
        "\nPunto 27 cerrado para los duplicados perceptuales "
        "revisados."
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    duplicates = load_duplicates()

    if args.apply:
        require(
            DECISIONS_PATH.exists(),
            "Primero ejecuta el script sin --apply.",
        )

        decisions = read_csv(DECISIONS_PATH)
        decisions = validate_decisions(
            decisions, duplicates
        )
        apply_decisions(decisions, duplicates)
        return

    require(
        not OUTPUT_DIR.exists(),
        f"Ya existe:\n{OUTPUT_DIR}\n"
        "No se sobrescribirá la propuesta anterior.",
    )

    OUTPUT_DIR.mkdir(parents=True)

    proposals = build_proposals(duplicates)

    proposals.to_csv(
        DECISIONS_PATH, index=False, encoding="utf-8-sig"
    )

    print("PROPUESTA DE RESOLUCIÓN")
    print(
        proposals[
            [
                "pair_id",
                "treatment",
                "keep_image_path",
                "remove_image_path",
                "exclude_study_keys",
            ]
        ].to_string(index=False)
    )

    print(f"\nDecisiones:\n{DECISIONS_PATH}")
    print(
        "\nRevisa la propuesta. Para aprobar cada fila, "
        "cambia approved de no a yes."
    )
    print(
        "Si prefieres excluir un estudio completo en un par "
        "same-study, cambia treatment a exclude_study y "
        "rellena exclude_study_keys con el study_key."
    )
    print(
        "\nTodavía no se han creado nuevas particiones."
    )


if __name__ == "__main__":
    main()