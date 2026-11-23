"""
Inspección visual de candidatos del punto 27 relacionados con XR_FINGER.

Genera:
- Láminas con cuatro pares por página.
- CSV editable para registrar la revisión.
- Registro de ejecución.

No modifica imágenes, candidatos ni particiones.
"""

from pathlib import Path
from datetime import datetime
import argparse
import hashlib
import json
import textwrap

import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

from audit_exact_duplicates import locate_image
from summarize_image_geometry import ROOT, sha256_file


INPUT_PATH = (
    ROOT / "Results" / "T6_image_audit" / "point27"
    / "candidate_pairs_for_review.csv"
)

BASE_OUTPUT = (
    ROOT / "Results" / "T6_image_audit"
    / "point27" / "finger_visual_review"
)

PAIRS_PER_PAGE = 4

CARD_WIDTH = 1100
CARD_HEIGHT = 760
PAGE_HEADER = 75
MARGIN = 20

REVIEW_VALUES = [
    "pending",
    "same_image",
    "related_not_same_image",
    "different_images",
    "uncertain",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    ]

    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)

    try:
        return ImageFont.truetype("DejaVuSans.ttf", size=size)
    except OSError:
        return ImageFont.load_default()


TITLE_FONT = load_font(23)
TEXT_FONT = load_font(19)
SMALL_FONT = load_font(17)


def draw_wrapped(draw, position, text, font, width=63, fill="black"):
    x, y = position

    for line in textwrap.wrap(str(text), width=width) or [""]:
        draw.text((x, y), line, font=font, fill=fill)
        y += 25

    return y


def stable_pair_id(key_a, key_b):
    keys = sorted([key_a, key_b])
    digest = hashlib.sha256(
        "\n".join(keys).encode("utf-8")
    ).hexdigest()[:16]

    return f"FINGER_{digest}"


def load_pairs(args):
    require(INPUT_PATH.exists(), f"No se encuentra:\n{INPUT_PATH}")

    data = pd.read_csv(
        INPUT_PATH,
        dtype=str,
        keep_default_na=False,
    )

    required = {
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
    }

    require(
        required.issubset(data.columns),
        f"Faltan columnas: {sorted(required - set(data.columns))}",
    )

    require(
        data["same_file_sha256"].str.lower().eq("false").all(),
        "El archivo de entrada contiene pares exactos "
        "o valores no reconocidos.",
    )

    if args.finger_only:
        selected = (
            data["region_a"].eq("XR_FINGER")
            & data["region_b"].eq("XR_FINGER")
        )
    else:
        selected = (
            data["region_a"].eq("XR_FINGER")
            | data["region_b"].eq("XR_FINGER")
        )

    data = data.loc[selected].copy()

    for column in ["phash_distance", "dhash_distance"]:
        data[column] = pd.to_numeric(data[column], errors="raise")

    data["cross_partition"] = (
        data["partition_a"] != data["partition_b"]
    )

    data["label_conflict"] = (
        data["label_a"] != data["label_b"]
    )

    data = data.loc[
        data["phash_distance"].le(args.max_distance)
    ].copy()

    if args.cross_partition_only:
        data = data.loc[data["cross_partition"]].copy()

    require(not data.empty, "No hay pares con estos filtros.")

    data["pair_id"] = [
        stable_pair_id(a, b)
        for a, b in zip(data["image_key_a"], data["image_key_b"])
    ]

    require(
        not data["pair_id"].duplicated().any(),
        "Se han detectado pares repetidos o IDs no únicos.",
    )

    # Primero distancia baja; dentro de cada distancia,
    # primero cruces de partición y discrepancias de etiqueta.
    data = data.sort_values(
        [
            "phash_distance",
            "cross_partition",
            "label_conflict",
            "image_key_a",
            "image_key_b",
        ],
        ascending=[True, False, False, True, True],
    ).reset_index(drop=True)

    data["review_order"] = range(1, len(data) + 1)
    data["sheet_number"] = data.index // PAIRS_PER_PAGE + 1
    data["slot_on_sheet"] = data.index % PAIRS_PER_PAGE + 1

    data["sheet_file"] = data["sheet_number"].map(
        lambda number: f"sheets/finger_pairs_{number:04d}.jpg"
    )

    return data


def load_preview(image_key, autocontrast):
    path = locate_image(image_key)

    with Image.open(path) as source:
        gray = ImageOps.exif_transpose(source).convert("L")
        original_size = gray.size

        if autocontrast:
            gray = ImageOps.autocontrast(gray, cutoff=0)

        preview = gray.copy()

    return preview, original_size


def draw_image_panel(page, draw, row, side, x, y, args):
    panel_width = 510
    image_height = 440

    preview, original_size = load_preview(
        row[f"image_key_{side}"],
        args.autocontrast,
    )

    # Solo se modifica una copia para la lámina.
    preview.thumbnail(
        (panel_width - 10, image_height - 10),
        Image.Resampling.LANCZOS,
    )

    draw.rectangle(
        [x, y, x + panel_width, y + image_height],
        fill="black",
        outline="#777777",
        width=1,
    )

    paste_x = x + (panel_width - preview.width) // 2
    paste_y = y + (image_height - preview.height) // 2

    page.paste(preview.convert("RGB"), (paste_x, paste_y))

    text_y = y + image_height + 8

    lines = [
        f"{side.upper()} | {row[f'partition_{side}']}",
        f"{row[f'patient_id_{side}']} | "
        f"{row[f'region_{side}']} | "
        f"etiqueta={row[f'label_{side}']}",
        row[f"study_key_{side}"],
        f"{Path(row[f'image_key_{side}']).name} | "
        f"{original_size[0]} x {original_size[1]} px",
    ]

    for line in lines:
        text_y = draw_wrapped(
            draw,
            (x, text_y),
            line,
            SMALL_FONT,
            width=48,
        )


def draw_pair(page, row, x, y, args):
    draw = ImageDraw.Draw(page)

    draw.rectangle(
        [
            x,
            y,
            x + CARD_WIDTH - 10,
            y + CARD_HEIGHT - 10,
        ],
        outline="#999999",
        width=2,
    )

    header = (
        f"Par {row['review_order']} | {row['pair_id']}"
    )

    draw.text(
        (x + 15, y + 12),
        header,
        font=TITLE_FONT,
        fill="black",
    )

    details = (
        f"pHash={row['phash_distance']} | "
        f"dHash={row['dhash_distance']} | "
        f"entre particiones: "
        f"{'SI' if row['cross_partition'] else 'NO'} | "
        f"etiquetas distintas: "
        f"{'SI' if row['label_conflict'] else 'NO'}"
    )

    draw_wrapped(
        draw,
        (x + 15, y + 47),
        details,
        TEXT_FONT,
        width=88,
    )

    draw_image_panel(
        page, draw, row, "a",
        x + 20, y + 110, args,
    )

    draw_image_panel(
        page, draw, row, "b",
        x + 565, y + 110, args,
    )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--finger-only",
        action="store_true",
        help="Seleccionar solo pares dedo-dedo.",
    )

    parser.add_argument(
        "--cross-partition-only",
        action="store_true",
        help="Seleccionar solo pares entre particiones.",
    )

    parser.add_argument(
        "--max-distance",
        type=int,
        choices=[0, 2, 4],
        default=4,
        help="Distancia pHash máxima. Por defecto: 4.",
    )

    parser.add_argument(
        "--autocontrast",
        action="store_true",
        help=(
            "Aplicar autocontraste individual a las copias "
            "de visualización. No modifica originales."
        ),
    )

    args = parser.parse_args()

    suffix = (
        "finger_only" if args.finger_only else "finger_any_region"
    )

    suffix += f"_d{args.max_distance}"

    if args.cross_partition_only:
        suffix += "_cross_partition"

    suffix += (
        "_autocontrast" if args.autocontrast else "_unaltered"
    )

    output_dir = BASE_OUTPUT / suffix

    require(
        not output_dir.exists(),
        f"La carpeta ya existe:\n{output_dir}\n"
        "No se sobrescribirán láminas ni anotaciones.",
    )

    data = load_pairs(args)

    # Comprueba las rutas antes de generar las láminas.
    keys = sorted(
        set(data["image_key_a"]) | set(data["image_key_b"])
    )

    for key in keys:
        locate_image(key)

    sheets_dir = output_dir / "sheets"
    sheets_dir.mkdir(parents=True)

    review = data.copy()
    review["review_decision"] = "pending"
    review["review_notes"] = ""
    review["reviewer"] = ""
    review["reviewed_at"] = ""

    review.to_csv(
        output_dir / "finger_pair_review.csv",
        index=False,
        encoding="utf-8-sig",
    )

    n_sheets = int(data["sheet_number"].max())

    print(f"Pares seleccionados: {len(data)}", flush=True)
    print(f"Imágenes únicas: {len(keys)}", flush=True)
    print(f"Láminas previstas: {n_sheets}", flush=True)

    for sheet_number, subset in data.groupby("sheet_number"):
        page = Image.new(
            "RGB",
            (
                2 * CARD_WIDTH + 2 * MARGIN,
                2 * CARD_HEIGHT + PAGE_HEADER + 2 * MARGIN,
            ),
            "white",
        )

        draw = ImageDraw.Draw(page)

        mode = (
            "AUTOCONTRASTE INDIVIDUAL"
            if args.autocontrast
            else "SIN AJUSTE DE CONTRASTE"
        )

        draw.text(
            (MARGIN, 18),
            f"Candidatos relacionados con dedo | "
            f"Lamina {sheet_number}/{n_sheets} | {mode}",
            font=TITLE_FONT,
            fill="black",
        )

        for local_index, (_, row) in enumerate(subset.iterrows()):
            column = local_index % 2
            line = local_index // 2

            x = MARGIN + column * CARD_WIDTH
            y = MARGIN + PAGE_HEADER + line * CARD_HEIGHT

            draw_pair(page, row, x, y, args)

        page.save(
            sheets_dir / f"finger_pairs_{sheet_number:04d}.jpg",
            quality=95,
            subsampling=0,
        )

        if sheet_number % 10 == 0 or sheet_number == n_sheets:
            print(
                f"  Láminas: {sheet_number}/{n_sheets}",
                flush=True,
            )

    metadata = {
        "created_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "status": "completed",
        "input_file": str(INPUT_PATH.relative_to(ROOT)),
        "input_sha256": sha256_file(INPUT_PATH),
        "filters": vars(args),
        "n_pairs": len(data),
        "n_unique_images": len(keys),
        "n_sheets": n_sheets,
        "pairs_per_sheet": PAIRS_PER_PAGE,
        "sort_order": (
            "pHash ascending, cross-partition first, "
            "label discrepancy first, image keys"
        ),
        "review_decisions": REVIEW_VALUES,
        "display": (
            "EXIF transpose; grayscale; preserve aspect ratio; "
            "fit into panel; optional individual autocontrast; "
            "JPEG preview"
        ),
        "notes": [
            "Review candidates, not confirmed duplicates.",
            "Panel scaling may hide fine differences.",
            "Open originals for uncertain cases.",
            "No original files or partitions were modified.",
        ],
    }

    with (output_dir / "run_metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print(f"\nResultados guardados en:\n{output_dir}")
    print("\nTabla de revisión: finger_pair_review.csv")
    print("No se han modificado imágenes ni particiones.")


if __name__ == "__main__":
    main()