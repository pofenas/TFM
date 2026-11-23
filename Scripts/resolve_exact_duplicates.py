"""
Resolución del punto 26 mediante exclusión de estudios completos.

Primera ejecución:
    python3 resolve_exact_duplicates.py

Aplicación tras revisar decisions.csv:
    python3 resolve_exact_duplicates.py --apply

No borra imágenes ni modifica splits_v3_filtered.
"""

from pathlib import Path
from datetime import datetime
import argparse
import hashlib
import json
import textwrap

import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

from summarize_image_geometry import (
    ROOT,
    prepare_data,
    sha256_file,
)
from audit_exact_duplicates import locate_image


AUDIT_DIR = ROOT / "Results" / "T6_image_audit" / "point26"
OUTPUT_DIR = AUDIT_DIR / "resolution"
DECISIONS_PATH = OUTPUT_DIR / "decisions.csv"

SOURCE_SPLITS = ROOT / "Data" / "splits_v3_filtered"
TARGET_SPLITS = ROOT / "Data" / "splits_v4_deduplicated"

HASH_PATH = AUDIT_DIR / "image_file_hashes.csv"
MEMBERS_PATH = AUDIT_DIR / "exact_duplicate_members.csv"

PARTITIONS = ["train_internal", "val_internal", "test_final"]
RANK = {"train_internal": 0, "val_internal": 1, "test_final": 2}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path):
    require(path.exists(), f"No se encuentra:\n{path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def load_data():
    data, _ = prepare_data()
    hashes = read_csv(HASH_PATH)
    members = read_csv(MEMBERS_PATH)

    require(
        set(data["image_key"]) == set(hashes["image_key"]),
        "El conjunto filtrado no coincide con el auditado.",
    )
    require(
        not hashes["image_key"].duplicated().any(),
        "Hay claves repetidas en los hashes.",
    )

    data = data.merge(
        hashes[["image_key", "sha256"]],
        on="image_key",
        validate="one_to_one",
    )

    # Comprueba también que los miembros pertenecen al mismo estudio.
    lookup = data.set_index("image_key")

    for column in ["study_key", "partition"]:
        require(
            members["image_key"].map(lookup[column])
            .eq(members[column]).all(),
            f"Inconsistencia en {column} de los duplicados.",
        )

    duplicated = data.loc[
        data["sha256"].duplicated(keep=False)
    ]

    require(
        set(duplicated["image_key"]) == set(members["image_key"]),
        "Los miembros no concuerdan con los hashes duplicados.",
    )

    require(
        members["duplicate_group"].nunique() == 5,
        "Se esperaban los cinco grupos revisados del punto 26.",
    )

    return data, members


def study_summary(data, study_keys):
    subset = data.loc[data["study_key"].isin(study_keys)]

    return subset.groupby(
        ["study_key", "partition", "patient_id", "region", "label"],
        as_index=False,
    ).agg(n_images=("image_key", "size"))


def propose_decisions(data, members):
    affected = study_summary(data, set(members["study_key"]))
    info = affected.set_index("study_key")

    # Agrupa los dos hashes que conectan el mismo par de estudios.
    edges = {}

    for group_id, group in members.groupby("duplicate_group"):
        studies = sorted(group["study_key"].unique())
        require(
            len(studies) == 2,
            f"{group_id} no conecta exactamente dos estudios.",
        )
        edges.setdefault(tuple(studies), []).append(group_id)

    records = []

    for number, (studies, groups) in enumerate(
        sorted(edges.items()), start=1
    ):
        a, b = studies
        partition_a = info.loc[a, "partition"]
        partition_b = info.loc[b, "partition"]

        if RANK[partition_a] != RANK[partition_b]:
            keep = max(
                studies,
                key=lambda key: RANK[info.loc[key, "partition"]],
            )
            reason = "preserve_evaluation_partition"
        else:
            keep = sorted(
                studies,
                key=lambda key: (
                    -int(info.loc[key, "n_images"]),
                    key,
                ),
            )[0]
            reason = "more_images_then_lexicographic"

        exclude = b if keep == a else a

        records.append(
            {
                "case_id": f"CASE_{number:02d}",
                "duplicate_groups": "|".join(sorted(groups)),
                "study_a": a,
                "partition_a": partition_a,
                "n_images_a": int(info.loc[a, "n_images"]),
                "study_b": b,
                "partition_b": partition_b,
                "n_images_b": int(info.loc[b, "n_images"]),
                "keep_study": keep,
                "exclude_study": exclude,
                "criterion": reason,
                "approved": "no",
                "notes": "",
            }
        )

    decisions = pd.DataFrame(records)

    require(
        len(decisions) == 4,
        "Se esperaban cuatro relaciones entre estudios.",
    )

    return affected, decisions


def create_study_sheets(data, affected):
    sheets = OUTPUT_DIR / "study_sheets"
    sheets.mkdir()

    index_records = []

    for number, study in enumerate(
        sorted(affected["study_key"]), start=1
    ):
        images = data.loc[
            data["study_key"].eq(study)
        ].sort_values("image_key")

        records = images.to_dict("records")

        # Seis imágenes por página, sin omitir proyecciones.
        for start in range(0, len(records), 6):
            page_number = start // 6 + 1

            page = Image.new("RGB", (1500, 1240), "white")
            draw = ImageDraw.Draw(page)

            heading = (
                f"{study} | {records[0]['partition']} | "
                f"etiqueta={records[0]['label']} | "
                f"{len(records)} imagenes | pagina {page_number}"
            )

            for line_number, line in enumerate(
                textwrap.wrap(heading, width=110)
            ):
                draw.text(
                    (20, 15 + line_number * 25),
                    line,
                    fill="black",
                    font=font(20),
                )

            for slot, row in enumerate(records[start:start + 6]):
                x = (slot % 3) * 500
                y = 100 + (slot // 3) * 560

                with Image.open(locate_image(row["image_key"])) as im:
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
                    Path(row["image_key"]).name,
                    fill="black",
                    font=font(19),
                )

            filename = f"study_{number:02d}_page_{page_number:02d}.jpg"

            page.save(sheets / filename, quality=95)

            index_records.append(
                {
                    "study_key": study,
                    "sheet_file": f"study_sheets/{filename}",
                }
            )

    pd.DataFrame(index_records).to_csv(
        OUTPUT_DIR / "study_sheet_index.csv", index=False
    )


def validate_decisions(decisions, expected, data):
    require(
        set(decisions["case_id"]) == set(expected["case_id"])
        and len(decisions) == len(expected),
        "Faltan casos o hay casos repetidos en decisions.csv.",
    )

    expected = expected.set_index("case_id")

    for row in decisions.to_dict("records"):
        original = expected.loc[row["case_id"]]
        allowed = {original["study_a"], original["study_b"]}

        require(
            {row["keep_study"], row["exclude_study"]} == allowed,
            f"Selección incorrecta en {row['case_id']}.",
        )

        require(
            str(row["approved"]).strip().lower() == "yes",
            f"Falta approved=yes en {row['case_id']}.",
        )

        exclude_partition = data.loc[
            data["study_key"].eq(row["exclude_study"]),
            "partition",
        ].unique()

        require(
            list(exclude_partition) == ["train_internal"],
            "Este procedimiento solo autoriza exclusiones "
            "del entrenamiento.",
        )

    require(
        decisions["exclude_study"].nunique() == 4,
        "Se esperaban cuatro estudios distintos para excluir.",
    )


def apply_decisions(data, decisions):
    require(
        not TARGET_SPLITS.exists(),
        f"Ya existe:\n{TARGET_SPLITS}\nNo se sobrescribirá.",
    )

    excluded_keys = set(decisions["exclude_study"])
    removed = data.loc[data["study_key"].isin(excluded_keys)].copy()
    retained = data.loc[~data["study_key"].isin(excluded_keys)].copy()

    require(
        not retained["sha256"].duplicated().any(),
        "La propuesta no elimina todas las coincidencias exactas.",
    )

    require(
        not retained.groupby("patient_id")["partition"]
        .nunique().gt(1).any(),
        "Hay pacientes compartidos entre particiones.",
    )

    kept_studies = set(retained["study_key"])

    require(
        not (excluded_keys & kept_studies),
        "Algún estudio excluido sigue presente.",
    )

    # Los estudios conservados mantienen todas sus imágenes.
    original_counts = data.groupby("study_key").size()
    retained_counts = retained.groupby("study_key").size()

    require(
        retained_counts.eq(
            original_counts.reindex(retained_counts.index)
        ).all(),
        "Se ha dejado incompleto un estudio conservado.",
    )

    # Verifica que los archivos siguen siendo los auditados.
    print("Verificando SHA-256 de los estudios implicados...", flush=True)

    affected_keys = set(decisions["study_a"]) | set(decisions["study_b"])

    for row in data.loc[
        data["study_key"].isin(affected_keys)
    ].itertuples(index=False):
        require(
            sha256_file(locate_image(row.image_key)) == row.sha256,
            f"Ha cambiado un archivo: {row.image_key}",
        )

    # Prepara los nuevos CSV en memoria antes de escribirlos.
    outputs = {}

    for partition in PARTITIONS:
        source = SOURCE_SPLITS / f"{partition}_images.csv"
        table = read_csv(source)

        outputs[source.name] = table.loc[
            ~table["study_key"].isin(excluded_keys)
        ].copy()

        require(
            len(outputs[source.name])
            == retained["partition"].eq(partition).sum(),
            f"Recuento inesperado en {partition}.",
        )

        # Si hay listados por estudio, conserva su esquema.
        study_path = SOURCE_SPLITS / f"{partition}_studies.csv"

        if study_path.exists():
            study_table = read_csv(study_path)

            require(
                "study_key" in study_table.columns,
                f"Falta study_key en {study_path.name}.",
            )

            require(
                set(study_table["study_key"])
                == set(table["study_key"]),
                f"El listado de estudios no coincide: {partition}.",
            )

            outputs[study_path.name] = study_table.loc[
                ~study_table["study_key"].isin(excluded_keys)
            ].copy()

    records = []

    for partition in PARTITIONS:
        before = data.loc[data["partition"].eq(partition)]
        after = retained.loc[retained["partition"].eq(partition)]

        records.append(
            {
                "partition": partition,
                "images_before": len(before),
                "images_excluded": len(before) - len(after),
                "images_after": len(after),
                "studies_before": before["study_key"].nunique(),
                "studies_after": after["study_key"].nunique(),
                "patients_before": before["patient_id"].nunique(),
                "patients_after": after["patient_id"].nunique(),
            }
        )

    impact = pd.DataFrame(records)

    TARGET_SPLITS.mkdir(parents=True)

    for name, table in outputs.items():
        table.to_csv(
            TARGET_SPLITS / name,
            index=False,
            encoding="utf-8-sig",
        )

    removed.to_csv(
        OUTPUT_DIR / "excluded_images.csv",
        index=False,
        encoding="utf-8-sig",
    )

    study_summary(data, excluded_keys).to_csv(
        OUTPUT_DIR / "excluded_studies.csv",
        index=False,
        encoding="utf-8-sig",
    )

    impact.to_csv(
        OUTPUT_DIR / "final_impact.csv", index=False
    )

    manifest = {
        "created_at": datetime.now().astimezone().isoformat(),
        "status": "completed",
        "source_splits": str(SOURCE_SPLITS),
        "target_splits": str(TARGET_SPLITS),
        "n_excluded_studies": len(excluded_keys),
        "n_excluded_images": len(removed),
        "n_retained_images": len(retained),
        "n_exact_duplicate_groups_remaining": 0,
        "conserved_studies_keep_all_filtered_images": True,
        "decisions_sha256": sha256_file(DECISIONS_PATH),
        "source_hash_table_sha256": sha256_file(HASH_PATH),
        "scope": (
            "Exact file duplicates in the filtered dataset; "
            "perceptual candidates are outside this closure"
        ),
        "outputs": list(outputs),
        "notes": [
            "Original images and splits_v3_filtered unchanged.",
            "Only image CSVs and available study CSVs were written.",
            "Previous quality exclusions remain in force.",
        ],
    }

    for path in [
        OUTPUT_DIR / "closure_point26.json",
        TARGET_SPLITS / "deduplication_manifest.json",
    ]:
        with path.open("w", encoding="utf-8") as file:
            json.dump(manifest, file, ensure_ascii=False, indent=2)

    print("\nIMPACTO FINAL")
    print(impact.to_string(index=False))
    print("\nDuplicados exactos restantes: 0")
    print("Todos los estudios conservados mantienen sus imágenes.")
    print(f"\nNuevos listados:\n{TARGET_SPLITS}")
    print("\nPunto 26 cerrado para los duplicados exactos de archivo.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    data, members = load_data()
    affected, proposal = propose_decisions(data, members)

    if args.apply:
        require(
            DECISIONS_PATH.exists(),
            "Primero ejecuta el script sin --apply.",
        )

        decisions = read_csv(DECISIONS_PATH)
        validate_decisions(decisions, proposal, data)
        apply_decisions(data, decisions)
        return

    require(
        not OUTPUT_DIR.exists(),
        f"Ya existe:\n{OUTPUT_DIR}\n"
        "No se sobrescribirá el informe ni las decisiones.",
    )

    OUTPUT_DIR.mkdir(parents=True)

    affected.to_csv(
        OUTPUT_DIR / "affected_studies.csv",
        index=False,
        encoding="utf-8-sig",
    )

    proposal.to_csv(
        DECISIONS_PATH, index=False, encoding="utf-8-sig"
    )

    excluded = set(proposal["exclude_study"])

    study_summary(data, excluded).to_csv(
        OUTPUT_DIR / "proposed_excluded_studies.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("Generando láminas de los estudios afectados...", flush=True)
    create_study_sheets(data, affected)

    print("\nESTUDIOS AFECTADOS")
    print(affected.to_string(index=False))

    print("\nPROPUESTA")
    print(
        proposal[
            ["case_id", "keep_study", "exclude_study", "criterion"]
        ].to_string(index=False)
    )

    print(
        "\nImágenes que se excluirían:",
        int(data["study_key"].isin(excluded).sum()),
    )

    print(f"\nResultados:\n{OUTPUT_DIR}")
    print("\nRevisa las láminas y decisions.csv.")
    print("Para aprobar cada fila, cambia approved de no a yes.")
    print("Después ejecuta el script con --apply.")
    print("\nTodavía no se han creado nuevas particiones.")


if __name__ == "__main__":
    main()