"""
Genera un HTML de revision visual de los falsos negativos comunes.

Un falso negativo comun es un estudio patologico clasificado como normal
por la CNN y por DenseNet-169 con los umbrales seleccionados en val_internal.
"""

import argparse
import html
import json
from pathlib import Path

import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all-predictions", required=True)
    parser.add_argument("--metadata-images", required=True)
    parser.add_argument("--image-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    predictions = pd.read_csv(args.all_predictions)
    metadata = pd.read_csv(args.metadata_images)

    common = predictions[predictions["false_negative_both"] == 1].copy()

    if common.empty:
        raise RuntimeError("No se encontraron falsos negativos comunes")

    metadata = metadata.rename(columns={"study_id": "study_key"})

    metadata = metadata[
        metadata["study_key"].isin(common["study_key"])
    ].copy()

    if "image_path" not in metadata.columns:
       raise ValueError("El metadata debe incluir una columna 'image_path'")

    metadata["absolute_path"] = metadata["image_path"].apply(
        lambda path: str((Path(args.image_root) / path).resolve())
    )

    cards = []

    for _, study in common.sort_values("study_key").iterrows():
        study_images = metadata[metadata["study_key"] == study["study_key"]]

        images = []
        for _, image in study_images.iterrows():
            images.append(
                f"""
                <div class="image-card">
                  <img src="file://{html.escape(image['absolute_path'])}">
                  <p>{html.escape(str(image['image_path']))}</p>
                </div>
                """
            )

        cards.append(
            f"""
            <div class="study-card">
              <h2>{html.escape(str(study['study_key']))}</h2>
              <p><strong>Region:</strong> {html.escape(str(study.get('region', 'No disponible')))}</p>
              <p><strong>Etiqueta real:</strong> patologico</p>
              <p><strong>Probabilidad CNN:</strong> {study['cnn_probability']:.4f}</p>
              <p><strong>Probabilidad DenseNet-169:</strong> {study['densenet_probability']:.4f}</p>
              <div class="images">{''.join(images)}</div>
            </div>
            """
        )

    page = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
      <meta charset="utf-8">
      <title>Revision de falsos negativos comunes</title>
      <style>
        body {{ font-family: Arial, sans-serif; margin: 24px; }}
        .study-card {{
          border: 1px solid #ccc; border-radius: 8px;
          padding: 16px; margin-bottom: 24px;
        }}
        .images {{ display: flex; flex-wrap: wrap; gap: 16px; }}
        .image-card {{ max-width: 360px; }}
        img {{ max-width: 100%; border: 1px solid #999; }}
      </style>
    </head>
    <body>
      <h1>Revision de falsos negativos comunes</h1>
      <p>Estudios patologicos clasificados como normales por ambos modelos en test_final.</p>
      <p>Numero de estudios: {len(common)}</p>
      {''.join(cards)}
    </body>
    </html>
    """

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")

    print(f"HTML generado: {output}")


if __name__ == "__main__":
    main()