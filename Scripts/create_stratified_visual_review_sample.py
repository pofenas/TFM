#!/usr/bin/env python3
"""
Mini-revisión visual estratificada por región anatómica y etiqueta.

Selecciona 2 estudios por cada combinación región x etiqueta (7 x 2 = 14 estudios).
De cada estudio seleccionado incluye todas sus imágenes disponibles en el manifiesto final.

Entradas preferentes:
    Data/splits_v5_perceptual_deduplicated/train_internal_images.csv
    Data/splits_v5_perceptual_deduplicated/val_internal_images.csv
    Data/splits_v5_perceptual_deduplicated/test_final_images.csv

Si no existen, utiliza metadata_images.csv como alternativa, pero advierte de que
puede incluir imágenes excluidas en el filtrado final.

Salidas:
    Results/T6_image_audit/stratified_visual_review_sample.csv
    Results/T6_image_audit/stratified_visual_review_sample.html

La selección es determinista mediante semilla 2026. No modifica imágenes ni etiquetas.
"""

from __future__ import annotations

import base64
import io
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

SEED = 2026
STUDIES_PER_STRATUM = 2
IMAGE_SIZE = 224

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "Data"
SPLIT_DIR = DATA_DIR / "splits_v5_perceptual_deduplicated"
AUDIT_DIR = ROOT / "Results" / "T6_image_audit"

SAMPLE_CSV = AUDIT_DIR / "stratified_visual_review_sample.csv"
SAMPLE_HTML = AUDIT_DIR / "stratified_visual_review_sample.html"

REGIONS = [
    "XR_SHOULDER",
    "XR_HUMERUS",
    "XR_ELBOW",
    "XR_FOREARM",
    "XR_WRIST",
    "XR_HAND",
    "XR_FINGER",
]

LABELS = {
    0: "negative",
    1: "positive",
}


def load_manifest() -> tuple[pd.DataFrame, str]:
    split_files = [
        SPLIT_DIR / "train_internal_images.csv",
        SPLIT_DIR / "val_internal_images.csv",
        SPLIT_DIR / "test_final_images.csv",
    ]

    if all(path.exists() for path in split_files):
        frames = [pd.read_csv(path, dtype=str, keep_default_na=False) for path in split_files]
        df = pd.concat(frames, ignore_index=True)
        source = "manifiestos finales de las particiones"
    else:
        fallback = DATA_DIR / "metadata_images.csv"
        if not fallback.exists():
            raise FileNotFoundError(
                "No se han encontrado los manifiestos finales ni metadata_images.csv."
            )
        df = pd.read_csv(fallback, dtype=str, keep_default_na=False)
        source = "metadata_images.csv (alternativa; puede incluir imágenes excluidas)"

    required = {"image_path", "study_key", "patient_id", "region", "label", "partition"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas obligatorias: {sorted(missing)}")

    df["label"] = df["label"].astype(int)
    return df, source


def select_sample(df: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)

    studies = (
        df.groupby(["region", "label", "study_key"], as_index=False)
        .agg(
            patient_id=("patient_id", "first"),
            partition=("partition", "first"),
            n_images=("image_path", "size"),
        )
    )

    selected_study_keys: list[str] = []

    for region in REGIONS:
        for label in [0, 1]:
            stratum = studies.loc[
                (studies["region"] == region) & (studies["label"] == label)
            ].copy()

            if stratum.empty:
                print(f"AVISO: no hay estudios para {region} / {LABELS[label]}.")
                continue

            if len(stratum) < STUDIES_PER_STRATUM:
                print(
                    f"AVISO: solo hay {len(stratum)} estudios para "
                    f"{region} / {LABELS[label]}; se seleccionan todos."
                )

            chosen = stratum.sample(
                n=min(STUDIES_PER_STRATUM, len(stratum)),
                random_state=rng,
            )
            selected_study_keys.extend(chosen["study_key"].tolist())

    sample = df.loc[df["study_key"].isin(selected_study_keys)].copy()
    sample = sample.sort_values(
        ["region", "label", "study_key", "image_path"],
        key=lambda col: col.map({region: i for i, region in enumerate(REGIONS)})
        if col.name == "region"
        else col,
    )
    return sample


def image_to_data_uri(path: Path, contrast_adjusted: bool = False) -> str:
    with Image.open(path) as image:
        image.load()
        if contrast_adjusted:
            gray = np.asarray(image.convert("L"), dtype=np.uint8)
            low, high = int(gray.min()), int(gray.max())
            if high > low:
                adjusted = (
                    (gray.astype(np.float32) - low) * 255.0 / (high - low)
                )
                adjusted = np.clip(adjusted, 0, 255).astype(np.uint8)
                image = Image.fromarray(adjusted, mode="L")
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=85)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def write_html(sample: pd.DataFrame) -> None:
    rows = []
    for _, row in sample.iterrows():
        image_path = ROOT / row["image_path"]
        if not image_path.exists():
            original_uri = ""
            adjusted_uri = ""
            error = "Imagen no encontrada"
        else:
            try:
                original_uri = image_to_data_uri(image_path, contrast_adjusted=False)
                adjusted_uri = image_to_data_uri(image_path, contrast_adjusted=True)
                error = ""
            except Exception as exc:
                original_uri = ""
                adjusted_uri = ""
                error = f"{type(exc).__name__}: {exc}"

        rows.append(
            f"""
            <section class="card">
              <h3>{row['region']} — {LABELS[int(row['label'])]} — {row['partition']}</h3>
              <p><strong>Estudio:</strong> {row['study_key']}<br>
                 <strong>Paciente:</strong> {row['patient_id']}<br>
                 <strong>Imagen:</strong> {row['image_path']}</p>
              <div class="images">
                <figure><img src="{original_uri}"><figcaption>Original</figcaption></figure>
                <figure><img src="{adjusted_uri}"><figcaption>Contraste ajustado</figcaption></figure>
              </div>
              <p class="error">{error}</p>
            </section>
            """
        )

    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Mini-revisión visual estratificada</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 24px; }}
.card {{ border: 1px solid #ccc; border-radius: 8px; padding: 16px; margin-bottom: 24px; }}
.images {{ display: flex; gap: 16px; flex-wrap: wrap; }}
figure {{ margin: 0; }}
img {{ max-width: 420px; max-height: 420px; border: 1px solid #999; }}
figcaption {{ font-size: 0.9rem; text-align: center; }}
.error {{ color: #b00020; }}
</style>
</head>
<body>
<h1>Mini-revisión visual estratificada</h1>
<p>Semilla: {SEED}. Estudios por estrato región-etiqueta: {STUDIES_PER_STRATUM}.</p>
{''.join(rows)}
</body>
</html>"""

    SAMPLE_HTML.write_text(html, encoding="utf-8")


def main() -> None:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    df, source = load_manifest()
    sample = select_sample(df)

    sample.insert(
        0,
        "review_status",
        "pending",
    )
    sample.insert(
        1,
        "visual_finding",
        "",
    )
    sample.insert(
        2,
        "review_notes",
        "",
    )
    sample.insert(
        3,
        "decision",
        "",
    )

    sample.to_csv(SAMPLE_CSV, index=False, encoding="utf-8-sig")
    write_html(sample)

    print(f"Fuente de datos: {source}")
    print(f"Imágenes seleccionadas: {len(sample)}")
    print(f"Estudios seleccionados: {sample['study_key'].nunique()}")
    print(f"CSV: {SAMPLE_CSV}")
    print(f"HTML: {SAMPLE_HTML}")


if __name__ == "__main__":
    main()
