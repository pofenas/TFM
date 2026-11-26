"""
Dimensiones, relación de aspecto y canales por región.

Lee las métricas ya calculadas y selecciona las imágenes incluidas
en splits_v3_filtered. No abre ni modifica imágenes originales.

Genera:
- Métricas por imagen del conjunto filtrado.
- Resúmenes globales y por región, con y sin desglose por partición.
- Distribución de modos y canales.
- Figuras de dimensiones, relación de aspecto y canales.
- Registro de ejecución.
"""

from pathlib import Path, PurePosixPath
from datetime import datetime
import hashlib
import json

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]

METRICS_PATH = (
    ROOT / "Results" / "T6_image_audit" / "image_content_metrics.csv"
)
SPLIT_DIR = ROOT / "Data" / "splits_v5_perceptual_deduplicated"
OUTPUT_DIR = ROOT / "Results" / "T6_image_audit" / "point24"

EXPECTED_COUNTS = {
    "train_internal": 31319,
    "val_internal": 5452,
    "test_final": 3196,
}

GEOMETRY_COLUMNS = [
    "width",
    "height",
    "aspect_ratio",
    "n_channels",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_table(path, required):
    if not path.exists():
        raise FileNotFoundError(f"No se encuentra:\n{path}")

    df = pd.read_csv(path, dtype=str, keep_default_na=False)

    missing = set(required) - set(df.columns)
    require(
        not missing,
        f"Faltan columnas en {path.name}: {sorted(missing)}",
    )

    for column in required:
        require(
            df[column].str.strip().ne("").all(),
            f"Hay valores vacíos en '{column}' de {path.name}.",
        )

    return df


def normalize_path(value):
    path = PurePosixPath(str(value).strip().replace("\\", "/"))

    require(
        not path.is_absolute() and ".." not in path.parts,
        f"Ruta no relativa o no segura: {value}",
    )

    parts = path.parts

    if parts[:2] == ("Data", "MURA-v1.1_files"):
        parts = parts[2:]

    if parts and parts[0] == "MURA-v1.1":
        parts = parts[1:]

    require(
        len(parts) == 5 and parts[0] in {"train", "valid"},
        f"Formato de ruta no reconocido: {value}",
    )

    return "/".join(parts)


def sha256_file(path):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def prepare_data():
    metrics = read_table(
        METRICS_PATH,
        [
            "image_path",
            "region",
            "patient_id",
            "mode",
            *GEOMETRY_COLUMNS,
        ],
    )

    require(
        "read_error" in metrics.columns,
        "Falta la columna read_error en las métricas.",
    )

    metrics["image_key"] = metrics["image_path"].map(normalize_path)

    require(
        not metrics["image_key"].duplicated().any(),
        "Hay imágenes duplicadas en el CSV de métricas.",
    )

    tables = []
    input_paths = [METRICS_PATH]

    for partition, expected in EXPECTED_COUNTS.items():
        path = SPLIT_DIR / f"{partition}_images.csv"

        table = read_table(
            path,
            [
                "image_path",
                "partition",
                "region",
                "patient_id",
                "study_key",
                "label",
            ],
        )

        require(
            table["partition"].eq(partition).all(),
            f"Partición incorrecta en {path.name}.",
        )

        require(
            len(table) == expected,
            f"Se esperaban {expected} imágenes en {path.name}, "
            f"pero hay {len(table)}.",
        )

        table["image_key"] = table["image_path"].map(normalize_path)

        tables.append(table)
        input_paths.append(path)

    splits = pd.concat(tables, ignore_index=True)

    require(
        not splits["image_key"].duplicated().any(),
        "Hay imágenes duplicadas dentro de las particiones o entre ellas.",
    )

    require(
        not splits.groupby("patient_id")["partition"]
        .nunique().gt(1).any(),
        "Hay pacientes compartidos entre particiones.",
    )

    selected_metrics = metrics[
        [
            "image_key",
            "region",
            "patient_id",
            "mode",
            "read_error",
            *GEOMETRY_COLUMNS,
        ]
    ].rename(
        columns={
            "region": "metric_region",
            "patient_id": "metric_patient_id",
        }
    )

    data = splits.merge(
        selected_metrics,
        on="image_key",
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    require(
        data["_merge"].eq("both").all(),
        "Hay imágenes filtradas sin correspondencia en las métricas.",
    )

    require(
        data["region"].eq(data["metric_region"]).all()
        and data["patient_id"].eq(data["metric_patient_id"]).all(),
        "No coinciden región o paciente entre métricas y particiones.",
    )

    require(
        data["read_error"].str.strip().eq("").all(),
        "Hay imágenes seleccionadas con errores de lectura registrados.",
    )

    for column in GEOMETRY_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="raise")

        require(
            np.isfinite(data[column]).all()
            and data[column].gt(0).all(),
            f"Hay valores no válidos en {column}.",
        )

    for column in ["width", "height", "n_channels"]:
        require(
            data[column].eq(np.floor(data[column])).all(),
            f"Hay valores no enteros en {column}.",
        )
        data[column] = data[column].astype(int)

    require(
        np.allclose(
            data["aspect_ratio"],
            data["width"] / data["height"],
            rtol=1e-8,
            atol=1e-10,
        ),
        "La relación de aspecto no coincide con anchura/altura.",
    )

    expected_channels = {"L": 1, "RGB": 3}

    require(
        data["mode"].isin(expected_channels).all(),
        "Se ha encontrado un modo distinto de L o RGB. "
        "Requiere revisión antes de continuar.",
    )

    require(
        data["mode"].map(expected_channels).eq(
            data["n_channels"]
        ).all(),
        "Hay inconsistencias entre modo y número de canales.",
    )

    data = data.drop(
        columns=["_merge", "metric_region", "metric_patient_id"]
    )

    return data, input_paths


def geometry_summary(data, group_columns):
    records = []

    for keys, group in data.groupby(group_columns, sort=True):
        if not isinstance(keys, tuple):
            keys = (keys,)

        record = dict(zip(group_columns, keys))
        record["n_images"] = len(group)

        for variable in ["width", "height", "aspect_ratio"]:
            values = group[variable]

            record.update(
                {
                    f"{variable}_min": values.min(),
                    f"{variable}_p05": values.quantile(0.05),
                    f"{variable}_p25": values.quantile(0.25),
                    f"{variable}_median": values.median(),
                    f"{variable}_p75": values.quantile(0.75),
                    f"{variable}_p95": values.quantile(0.95),
                    f"{variable}_max": values.max(),
                    f"{variable}_mean": values.mean(),
                    f"{variable}_std": values.std(ddof=1),
                }
            )

        records.append(record)

    return pd.DataFrame(records)


def channel_summary(data, group_columns):
    counts = (
        data.groupby(
            group_columns + ["mode", "n_channels"],
            as_index=False,
        )
        .size()
        .rename(columns={"size": "n_images"})
    )

    denominators = counts.groupby(group_columns)[
        "n_images"
    ].transform("sum")

    counts["pct_images_within_group"] = (
        100 * counts["n_images"] / denominators
    )

    return counts


def draw_boxplot(ax, data, regions, variable, title, ylabel):
    values = [
        data.loc[data["region"].eq(region), variable].to_numpy()
        for region in regions
    ]

    positions = np.arange(1, len(regions) + 1)

    ax.boxplot(
        values,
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


def create_figures(data, channels):
    regions = sorted(data["region"].unique())

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))

    draw_boxplot(
        axes[0], data, regions,
        "width", "Anchura", "Píxeles",
    )
    draw_boxplot(
        axes[1], data, regions,
        "height", "Altura", "Píxeles",
    )

    fig.suptitle("Dimensiones por región — conjunto filtrado")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "dimensions_by_region.png", dpi=300)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 6))

    draw_boxplot(
        ax, data, regions,
        "aspect_ratio",
        "Relación de aspecto por región — conjunto filtrado",
        "Anchura / altura",
    )

    ax.axhline(1, color="gray", linestyle="--", linewidth=1)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "aspect_ratio_by_region.png", dpi=300)
    plt.close(fig)

    percentages = channels.pivot(
        index="region",
        columns="mode",
        values="pct_images_within_group",
    ).reindex(index=regions, columns=["L", "RGB"]).fillna(0)

    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(regions))

    ax.bar(x, percentages["L"], label="L: 1 canal")
    ax.bar(
        x,
        percentages["RGB"],
        bottom=percentages["L"],
        label="RGB: 3 canales",
    )

    ax.set_xticks(x)
    ax.set_xticklabels(
        [region.removeprefix("XR_") for region in regions],
        rotation=45,
        ha="right",
    )
    ax.set_ylim(0, 100)
    ax.set_ylabel("Porcentaje de imágenes dentro de cada región")
    ax.set_title("Modos y canales por región — conjunto filtrado")
    ax.legend()

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "channels_by_region.png", dpi=300)
    plt.close(fig)


def main():
    data, input_paths = prepare_data()

    if OUTPUT_DIR.exists():
        raise FileExistsError(
            f"La carpeta de salida ya existe:\n{OUTPUT_DIR}\n"
            "No se sobrescribirá. Conserva o renombra los "
            "resultados anteriores antes de repetir la ejecución."
        )

    by_region = geometry_summary(data, ["region"])

    by_partition_region = geometry_summary(
        data, ["partition", "region"]
    )

    global_data = data.assign(scope="all_filtered_images")
    global_summary = geometry_summary(global_data, ["scope"])

    channels = channel_summary(data, ["region"])

    channels_by_partition = channel_summary(
        data, ["partition", "region"]
    )

    channels_global = channel_summary(global_data, ["scope"])

    OUTPUT_DIR.mkdir(parents=True)

    outputs = {
        "image_geometry_filtered.csv": data,
        "geometry_by_region.csv": by_region,
        "geometry_by_partition_region.csv": by_partition_region,
        "geometry_global.csv": global_summary,
        "channels_by_region.csv": channels,
        "channels_by_partition_region.csv": channels_by_partition,
        "channels_global.csv": channels_global,
    }

    for filename, table in outputs.items():
        table.to_csv(
            OUTPUT_DIR / filename,
            index=False,
            encoding="utf-8-sig",
        )

    create_figures(data, channels)

    run_metadata = {
        "created_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "scope": "Filtered analysis dataset",
        "n_images": len(data),
        "counts_by_partition": {
            key: int(value)
            for key, value in data["partition"].value_counts().items()
        },
        "aspect_ratio_definition": "width / height",
        "std_definition": "Sample standard deviation, ddof=1",
        "percentile_definition": (
            "Percentiles across images within each group; "
            "pandas linear interpolation"
        ),
        "channel_percentage_denominator": (
            "Number of images within the corresponding group"
        ),
        "figures": (
            "Regions pooled across train_internal, val_internal "
            "and test_final; boxplots include outlier markers"
        ),
        "notes": [
            "Original images were not reopened or modified.",
            "Pixel dimensions are not physical measurements.",
            "RGB mode does not establish whether channels differ.",
        ],
        "input_sha256": {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in input_paths
        },
    }

    with (OUTPUT_DIR / "run_metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(run_metadata, file, ensure_ascii=False, indent=2)

    print(f"Imágenes incluidas: {len(data)}")

    print("\nImágenes por partición:")
    print(data.groupby("partition").size().to_string())

    print("\nResumen de dimensiones por región:")
    print(
        by_region[
            [
                "region",
                "n_images",
                "width_min",
                "width_median",
                "width_max",
                "height_min",
                "height_median",
                "height_max",
                "aspect_ratio_min",
                "aspect_ratio_median",
                "aspect_ratio_max",
            ]
        ].to_string(index=False)
    )

    print("\nModos y canales globales:")
    print(channels_global.to_string(index=False))

    print(f"\nTablas y figuras guardadas en:\n{OUTPUT_DIR}")
    print("\nNo se han modificado las imágenes ni las particiones.")


if __name__ == "__main__":
    main()