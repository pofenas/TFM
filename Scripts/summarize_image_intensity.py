"""
Punto 25: resumen de estadísticas de intensidad por región.

Reutiliza prepare_data() del script del punto 24.
No abre imágenes ni modifica los datos de entrada.
"""

from pathlib import Path
from datetime import datetime
import json
import re

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from summarize_image_geometry import (
    ROOT,
    METRICS_PATH,
    prepare_data,
    normalize_path,
    sha256_file,
)


OUTPUT_DIR = ROOT / "Results" / "T6_image_audit" / "point25"

# Si la detección automática no reconoce una columna, puede indicarse aquí.
# Ejemplo: "gray_mean": "nombre_real_en_el_csv"
COLUMN_OVERRIDES = {
    "gray_mean": "mean_intensity",
    "gray_std": "std_intensity",
    "gray_p01": "p01_intensity",
    "gray_p05": "p05_intensity",
    "gray_p25": "p25_intensity",
    "gray_p50": "p50_intensity",
    "gray_p75": "p75_intensity",
    "gray_p95": "p95_intensity",
    "gray_p99": "p99_intensity",
}

ALIASES = {
    "gray_mean": [
        "gray_mean",
        "grayscale_mean",
        "intensity_mean",
        "mean_intensity",
        "pixel_mean",
        "mean_gray",
        "mean",
    ],
    "gray_std": [
        "gray_std",
        "grayscale_std",
        "intensity_std",
        "std_intensity",
        "pixel_std",
        "std_gray",
        "std",
        "stddev",
    ],
    "gray_p01": [
        "gray_p01", "gray_p1",
        "intensity_p01", "intensity_p1",
        "p01", "p1", "percentile_1",
    ],
    "gray_p05": [
        "gray_p05", "gray_p5",
        "intensity_p05", "intensity_p5",
        "p05", "p5", "percentile_5",
    ],
    "gray_p25": [
        "gray_p25", "intensity_p25",
        "p25", "percentile_25",
    ],
    "gray_p50": [
        "gray_p50", "gray_median",
        "intensity_p50", "intensity_median",
        "median_intensity",
        "p50", "percentile_50", "median",
    ],
    "gray_p75": [
        "gray_p75", "intensity_p75",
        "p75", "percentile_75",
    ],
    "gray_p95": [
        "gray_p95", "intensity_p95",
        "p95", "percentile_95",
    ],
    "gray_p99": [
        "gray_p99", "intensity_p99",
        "p99", "percentile_99",
    ],
}

REQUIRED_METRICS = [
    "gray_mean",
    "gray_std",
    "gray_p01",
    "gray_p99",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalize_column(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def resolve_columns(columns):
    mapping = {}

    for metric, aliases in ALIASES.items():
        if metric in COLUMN_OVERRIDES:
            source = COLUMN_OVERRIDES[metric]
            require(
                source in columns,
                f"La columna indicada para {metric} no existe: {source}",
            )
            mapping[metric] = source
            continue

        accepted = {normalize_column(alias) for alias in aliases}
        candidates = [
            column
            for column in columns
            if normalize_column(column) in accepted
        ]

        require(
            len(candidates) <= 1,
            f"Hay varias columnas candidatas para {metric}: {candidates}. "
            "Indica la correcta en COLUMN_OVERRIDES.",
        )

        if candidates:
            mapping[metric] = candidates[0]

    missing = [
        metric for metric in REQUIRED_METRICS
        if metric not in mapping
    ]

    require(
        not missing,
        "No se reconocen estas métricas necesarias: "
        f"{missing}\n"
        "Columnas disponibles:\n"
        f"{list(columns)}\n"
        "No se han generado resultados. "
        "Revisa los nombres o utiliza COLUMN_OVERRIDES.",
    )

    require(
        len(set(mapping.values())) == len(mapping),
        "Una misma columna se ha asignado a varias métricas.",
    )

    return mapping


def load_intensity_data():
    geometry, input_paths = prepare_data()

    metrics = pd.read_csv(
        METRICS_PATH,
        dtype=str,
        keep_default_na=False,
    )

    mapping = resolve_columns(metrics.columns)

    metrics["image_key"] = metrics["image_path"].map(normalize_path)

    selected = metrics[
        ["image_key", *mapping.values()]
    ].rename(
        columns={
            source: metric
            for metric, source in mapping.items()
        }
    )

    data = geometry.merge(
        selected,
        on="image_key",
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    require(
        data["_merge"].eq("both").all(),
        "Hay imágenes filtradas sin métricas de intensidad.",
    )

    data = data.drop(columns="_merge")

    for metric in mapping:
        data[metric] = pd.to_numeric(
            data[metric], errors="raise"
        )

        require(
            np.isfinite(data[metric]).all(),
            f"Hay valores ausentes o no finitos en {metric}.",
        )

        require(
            data[metric].ge(0).all(),
            f"Hay valores negativos en {metric}.",
        )

    percentile_metrics = [
        metric for metric in ALIASES
        if metric in mapping and metric.startswith("gray_p")
    ]

    for lower, upper in zip(
        percentile_metrics[:-1],
        percentile_metrics[1:],
    ):
        require(
            data[lower].le(data[upper] + 1e-9).all(),
            f"Hay percentiles desordenados: {lower} > {upper}.",
        )

    data["gray_p99_minus_p01"] = (
        data["gray_p99"] - data["gray_p01"]
    )

    return data, mapping, input_paths


def summarize(data, group_columns, metrics):
    rows = []

    for keys, group in data.groupby(group_columns, sort=True):
        if not isinstance(keys, tuple):
            keys = (keys,)

        identifiers = dict(zip(group_columns, keys))

        for metric in metrics:
            values = group[metric]

            rows.append(
                {
                    **identifiers,
                    "metric": metric,
                    "n_images": len(values),
                    "min": values.min(),
                    "p05": values.quantile(0.05),
                    "p25": values.quantile(0.25),
                    "median": values.median(),
                    "p75": values.quantile(0.75),
                    "p95": values.quantile(0.95),
                    "max": values.max(),
                    "mean": values.mean(),
                    "std_between_images": values.std(ddof=1),
                }
            )

    return pd.DataFrame(rows)


def draw_boxplot(ax, data, regions, metric, title, ylabel):
    arrays = [
        data.loc[data["region"].eq(region), metric].to_numpy()
        for region in regions
    ]

    positions = np.arange(1, len(regions) + 1)

    ax.boxplot(
        arrays,
        positions=positions,
        showfliers=True,
        flierprops={
            "marker": ".",
            "markersize": 2,
            "alpha": 0.2,
        },
    )

    ax.set_xticks(positions)
    ax.set_xticklabels(
        [region.removeprefix("XR_") for region in regions],
        rotation=45,
        ha="right",
    )

    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", alpha=0.25)


def create_figures(data):
    regions = sorted(data["region"].unique())

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))

    draw_boxplot(
        axes[0],
        data,
        regions,
        "gray_mean",
        "Media de intensidad de cada imagen",
        "Intensidad: escala del CSV de origen",
    )

    draw_boxplot(
        axes[1],
        data,
        regions,
        "gray_std",
        "Desviación de intensidad de cada imagen",
        "Desviación estándar intr imagen",
    )

    fig.suptitle(
        "Estadísticas de intensidad por región — conjunto filtrado"
    )
    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / "intensity_mean_std_by_region.png",
        dpi=300,
    )

    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))

    draw_boxplot(
        axes[0],
        data,
        regions,
        "gray_p01",
        "Percentil 1 de intensidad de cada imagen",
        "Intensidad: escala del CSV de origen",
    )

    draw_boxplot(
        axes[1],
        data,
        regions,
        "gray_p99",
        "Percentil 99 de intensidad de cada imagen",
        "Intensidad: escala del CSV de origen",
    )

    fig.suptitle(
        "Percentiles de intensidad por región — conjunto filtrado"
    )
    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / "intensity_percentiles_by_region.png",
        dpi=300,
    )

    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 6))

    draw_boxplot(
        ax,
        data,
        regions,
        "gray_p99_minus_p01",
        "Amplitud P99 − P01 por región — conjunto filtrado",
        "Diferencia de intensidad",
    )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / "intensity_p99_minus_p01_by_region.png",
        dpi=300,
    )

    plt.close(fig)


def main():
    require(
        not OUTPUT_DIR.exists(),
        f"La carpeta de salida ya existe:\n{OUTPUT_DIR}\n"
        "No se sobrescribirá. Conserva o renombra los resultados "
        "anteriores antes de repetir la ejecución.",
    )

    data, mapping, input_paths = load_intensity_data()

    metrics = [
        *mapping.keys(),
        "gray_p99_minus_p01",
    ]

    global_data = data.assign(scope="all_filtered_images")

    global_summary = summarize(
        global_data, ["scope"], metrics
    )

    region_summary = summarize(
        data, ["region"], metrics
    )

    partition_region_summary = summarize(
        data, ["partition", "region"], metrics
    )

    partition_summary = summarize(
        data, ["partition"], metrics
    )

    selected_columns = [
        "image_path",
        "image_key",
        "partition",
        "region",
        "patient_id",
        "study_key",
        "label",
        "mode",
        "n_channels",
        *metrics,
    ]

    OUTPUT_DIR.mkdir(parents=True)

    tables = {
        "image_intensity_filtered.csv": data[selected_columns],
        "intensity_global.csv": global_summary,
        "intensity_by_region.csv": region_summary,
        "intensity_by_partition.csv": partition_summary,
        "intensity_by_partition_region.csv": partition_region_summary,
    }

    for filename, table in tables.items():
        table.to_csv(
            OUTPUT_DIR / filename,
            index=False,
            encoding="utf-8-sig",
        )

    column_mapping = pd.DataFrame(
        [
            {
                "output_metric": metric,
                "source_column": source,
            }
            for metric, source in mapping.items()
        ]
    )

    column_mapping.to_csv(
        OUTPUT_DIR / "intensity_column_mapping.csv",
        index=False,
        encoding="utf-8-sig",
    )

    create_figures(data)

    metadata = {
        "created_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "n_images": len(data),
        "counts_by_partition": {
            key: int(value)
            for key, value in data["partition"]
            .value_counts().items()
        },
        "source_column_mapping": mapping,
        "derived_metric": {
            "gray_p99_minus_p01": "gray_p99 - gray_p01"
        },
        "analysis_unit": "Image",
        "aggregation": (
            "Each image contributes equally. "
            "No pooling of all pixels across images."
        ),
        "source_intensity_scale": (
            "Preserved without rescaling; verify the original "
            "audit script for the exact conversion and scale."
        ),
        "percentiles_in_summary_tables": (
            "Percentiles across image-level metric values; "
            "pandas linear interpolation."
        ),
        "std_between_images": (
            "Sample standard deviation across images, ddof=1; "
            "distinct from gray_std within each image."
        ),
        "notes": [
            "Original images were not reopened or modified.",
            "No normalization parameters for training were fitted.",
            "No images were excluded by this script.",
            "Figures pool the three analysis partitions.",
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

    print(f"Imágenes incluidas: {len(data)}")

    print("\nImágenes por partición:")
    print(data.groupby("partition").size().to_string())

    print("\nCorrespondencia de columnas:")
    print(column_mapping.to_string(index=False))

    print("\nResumen global de las métricas:")
    print(
        global_summary[
            [
                "metric",
                "n_images",
                "min",
                "median",
                "max",
                "mean",
                "std_between_images",
            ]
        ].to_string(index=False)
    )

    medians = region_summary.pivot(
        index="region",
        columns="metric",
        values="median",
    )

    print("\nMediana de cada métrica por región:")
    print(medians.to_string())

    print(f"\nResultados guardados en:\n{OUTPUT_DIR}")
    print("\nNo se han modificado imágenes ni particiones.")


if __name__ == "__main__":
    main()