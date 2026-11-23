"""
Auditoría de contenido de imágenes MURA v1.1.

- Dimensiones, relación de aspecto y número de canales por región.
- Estadísticas de intensidad por región.
- Detección automática de imágenes potencialmente anómalas.

El script no modifica las imágenes originales.
"""

from pathlib import Path
import json
from datetime import datetime

import numpy as np
import pandas as pd
from PIL import Image, ImageStat
import matplotlib.pyplot as plt


# Rutas relativas a la raíz del proyecto
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "Data" / "MURA-v1.1_files"
METADATA_PATH = ROOT / "Results" / "metadata_images.csv"
OUTPUT_DIR = ROOT / "Results" / "T6_image_audit"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Umbrales para señalar posibles anomalías.
# Son criterios de detección, no diagnósticos ni decisiones de eliminación.
MIN_DIMENSION = 10
EXTREME_ASPECT_RATIO = 10.0
NEAR_BLACK_MAX_MEAN = 5.0
NEAR_WHITE_MIN_MEAN = 250.0
LOW_VARIANCE_STD = 1.0
EXTREME_DARK_FRACTION = 0.995
EXTREME_BRIGHT_FRACTION = 0.995


def load_metadata():
    if not METADATA_PATH.exists():
        raise FileNotFoundError(f"No se encuentra el metadato: {METADATA_PATH}")

    df = pd.read_csv(METADATA_PATH)

    required_columns = {
        "partition",
        "region",
        "patient_id",
        "study_id",
        "study_label",
        "label",
        "image_name",
        "image_path",
    }

    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas en metadata_images.csv: {sorted(missing)}")

    return df


def analyze_image(row):
    """Analiza una imagen y devuelve un diccionario con sus métricas."""
    relative_path = row["image_path"]
    image_path = DATA_DIR / relative_path

    result = {
        "partition": row["partition"],
        "region": row["region"],
        "patient_id": row["patient_id"],
        "study_id": row["study_id"],
        "study_label": row["study_label"],
        "label": row["label"],
        "image_name": row["image_name"],
        "image_path": relative_path,
        "file_exists": False,
        "read_error": "",
        "mode": "",
        "n_channels": np.nan,
        "width": np.nan,
        "height": np.nan,
        "aspect_ratio": np.nan,
        "min_intensity": np.nan,
        "max_intensity": np.nan,
        "mean_intensity": np.nan,
        "std_intensity": np.nan,
        "p01_intensity": np.nan,
        "p05_intensity": np.nan,
        "p25_intensity": np.nan,
        "p50_intensity": np.nan,
        "p75_intensity": np.nan,
        "p95_intensity": np.nan,
        "p99_intensity": np.nan,
        "dark_fraction": np.nan,
        "bright_fraction": np.nan,
        "n_unique_values": np.nan,
        "flags": "",
    }

    if not image_path.exists():
        result["read_error"] = "file_not_found"
        return result

    result["file_exists"] = True

    try:
        with Image.open(image_path) as img:
            img.load()

            result["mode"] = img.mode
            result["n_channels"] = len(img.getbands())
            result["width"] = img.width
            result["height"] = img.height

            if img.width > 0 and img.height > 0:
                result["aspect_ratio"] = img.width / img.height

            # Convertimos a escala de grises para obtener una medida de
            # intensidad comparable entre imágenes.
            gray = img.convert("L")
            arr = np.asarray(gray, dtype=np.uint8)

            result["min_intensity"] = int(arr.min())
            result["max_intensity"] = int(arr.max())
            result["mean_intensity"] = float(arr.mean())
            result["std_intensity"] = float(arr.std())

            percentiles = np.percentile(
                arr,
                [1, 5, 25, 50, 75, 95, 99],
            )

            result["p01_intensity"] = float(percentiles[0])
            result["p05_intensity"] = float(percentiles[1])
            result["p25_intensity"] = float(percentiles[2])
            result["p50_intensity"] = float(percentiles[3])
            result["p75_intensity"] = float(percentiles[4])
            result["p95_intensity"] = float(percentiles[5])
            result["p99_intensity"] = float(percentiles[6])

            result["dark_fraction"] = float((arr == 0).mean())
            result["bright_fraction"] = float((arr == 255).mean())
            result["n_unique_values"] = int(np.unique(arr).size)

            flags = []

            if result["width"] < MIN_DIMENSION or result["height"] < MIN_DIMENSION:
                flags.append("small_dimension")

            if (
                result["aspect_ratio"] >= EXTREME_ASPECT_RATIO
                or result["aspect_ratio"] <= 1 / EXTREME_ASPECT_RATIO
            ):
                flags.append("extreme_aspect_ratio")

            if result["n_unique_values"] <= 1:
                flags.append("constant_image")

            if result["mean_intensity"] <= NEAR_BLACK_MAX_MEAN:
                flags.append("near_black")

            if result["mean_intensity"] >= NEAR_WHITE_MIN_MEAN:
                flags.append("near_white")

            if result["std_intensity"] <= LOW_VARIANCE_STD:
                flags.append("low_variance")

            if result["dark_fraction"] >= EXTREME_DARK_FRACTION:
                flags.append("extreme_dark_fraction")

            if result["bright_fraction"] >= EXTREME_BRIGHT_FRACTION:
                flags.append("extreme_bright_fraction")

            result["flags"] = ";".join(flags)

    except Exception as exc:
        result["read_error"] = type(exc).__name__
        return result

    return result


def summarize_by_region(df):
    """Genera resúmenes por región y partición."""
    grouped = df.groupby(["partition", "region"], dropna=False)

    summary = grouped.agg(
        n_images=("image_path", "size"),
        n_errors=("read_error", lambda x: (x != "").sum()),
        n_flags=("flags", lambda x: (x != "").sum()),
        width_min=("width", "min"),
        width_p25=("width", lambda x: x.quantile(0.25)),
        width_median=("width", "median"),
        width_p75=("width", lambda x: x.quantile(0.75)),
        width_max=("width", "max"),
        height_min=("height", "min"),
        height_p25=("height", lambda x: x.quantile(0.25)),
        height_median=("height", "median"),
        height_p75=("height", lambda x: x.quantile(0.75)),
        height_max=("height", "max"),
        aspect_ratio_min=("aspect_ratio", "min"),
        aspect_ratio_median=("aspect_ratio", "median"),
        aspect_ratio_max=("aspect_ratio", "max"),
        mean_intensity_min=("mean_intensity", "min"),
        mean_intensity_median=("mean_intensity", "median"),
        mean_intensity_max=("mean_intensity", "max"),
        std_intensity_min=("std_intensity", "min"),
        std_intensity_median=("std_intensity", "median"),
        std_intensity_max=("std_intensity", "max"),
    ).reset_index()

    summary.to_csv(
        OUTPUT_DIR / "image_content_summary_by_region.csv",
        index=False,
        encoding="utf-8-sig",
    )

    return summary


def summarize_modes(df):
    """Resume los modos de imagen y el número de canales."""
    summary = (
        df.groupby(["partition", "region", "mode", "n_channels"], dropna=False)
        .size()
        .reset_index(name="n_images")
    )

    summary.to_csv(
        OUTPUT_DIR / "image_modes_by_region.csv",
        index=False,
        encoding="utf-8-sig",
    )

    return summary


def create_figures(df, summary):
    """Crea figuras descriptivas por región."""
    regions = sorted(df["region"].dropna().unique())

    # Dimensiones
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    for ax, variable, title in [
        (axes[0], "width", "Anchura"),
        (axes[1], "height", "Altura"),
    ]:
        data = [
            df.loc[df["region"] == region, variable].dropna().values
            for region in regions
        ]

        ax.boxplot(data,tick_labels=regions, showfliers=False, )
        ax.set_title(title)
        ax.set_ylabel("Píxeles")
        ax.tick_params(axis="x", rotation=45)

    fig.suptitle("Dimensiones de las imágenes por región")
    fig.tight_layout()
    fig.savefig(
        OUTPUT_DIR / "image_dimensions_by_region.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    # Intensidad media
    fig, ax = plt.subplots(figsize=(10, 6))

    data = [
        df.loc[df["region"] == region, "mean_intensity"].dropna().values
        for region in regions
    ]

    ax.boxplot(
        data,
        tick_labels=regions,
        showfliers=False,
    )
    ax.set_title("Intensidad media por región")
    ax.set_ylabel("Intensidad media (escala 0-255)")
    ax.tick_params(axis="x", rotation=45)

    fig.tight_layout()
    fig.savefig(
        OUTPUT_DIR / "image_mean_intensity_by_region.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

def write_run_metadata(n_images, n_errors):
    metadata = {
        "script": "audit_image_content.py",
        "execution_date": datetime.now().isoformat(timespec="seconds"),
        "input_metadata": str(METADATA_PATH.relative_to(ROOT)),
        "data_directory": str(DATA_DIR.relative_to(ROOT)),
        "n_images_expected": int(n_images),
        "n_images_analyzed": int(n_images - n_errors),
        "n_images_with_read_error": int(n_errors),
        "scope": [
            "dimensions",
            "aspect_ratio",
            "channels",
            "intensity_statistics",
            "automatic_anomaly_candidates",
        ],
        "notes": [
            "Las imágenes originales no se modifican.",
            "Las intensidades se calculan tras convertir cada imagen a escala de grises.",
            "Las alertas son candidatos para revisión visual, no decisiones de eliminación.",
        ],
    }

    with open(OUTPUT_DIR / "run_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


def main():
    print(f"Leyendo metadatos: {METADATA_PATH}")

    metadata = load_metadata()
    n_images = len(metadata)

    print(f"Imágenes esperadas: {n_images}")

    records = []

    for i, (_, row) in enumerate(metadata.iterrows(), start=1):
        records.append(analyze_image(row))

        if i % 2000 == 0 or i == n_images:
            print(f"Procesadas {i} de {n_images} imágenes")

    results = pd.DataFrame(records)

    results.to_csv(
        OUTPUT_DIR / "image_content_metrics.csv",
        index=False,
        encoding="utf-8-sig",
    )

    n_errors = (results["read_error"] != "").sum()
    n_flagged = (results["flags"] != "").sum()

    print(f"Imágenes con error de lectura: {n_errors}")
    print(f"Imágenes con alguna alerta automática: {n_flagged}")

    summary = summarize_by_region(results)
    modes = summarize_modes(results)

    print("Resumen por región guardado en:")
    print(OUTPUT_DIR / "image_content_summary_by_region.csv")

    print("Resumen de modos y canales guardado en:")
    print(OUTPUT_DIR / "image_modes_by_region.csv")

    create_figures(results, summary)
    write_run_metadata(n_images, n_errors)

    print(f"Auditoría completada. Resultados en: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()