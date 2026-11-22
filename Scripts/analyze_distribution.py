#!/usr/bin/env python3

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = SCRIPT_DIR.parent / "Results"
OUTPUT_DIR = RESULTS_DIR / "T5"

REGIONS = [
    "XR_ELBOW",
    "XR_FINGER",
    "XR_FOREARM",
    "XR_HAND",
    "XR_HUMERUS",
    "XR_SHOULDER",
    "XR_WRIST",
]

REGION_NAMES = {
    "XR_ELBOW": "Codo",
    "XR_FINGER": "Dedo",
    "XR_FOREARM": "Antebrazo",
    "XR_HAND": "Mano",
    "XR_HUMERUS": "Húmero",
    "XR_SHOULDER": "Hombro",
    "XR_WRIST": "Muñeca",
}


def load_metadata(filename: str, unit: str) -> pd.DataFrame:
    """Lee y comprueba las variables necesarias para T5."""
    path = RESULTS_DIR / filename

    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8",
    )

    required = {"partition", "region", "label", "study_id"}

    if unit == "images":
        required.add("image_path")

    missing = required - set(df.columns)

    if missing:
        raise ValueError(
            f"{filename}: faltan columnas: {sorted(missing)}"
        )

    if df.empty:
        raise ValueError(f"{filename}: no contiene registros.")

    if not df["partition"].isin(["train", "valid"]).all():
        raise ValueError(f"{filename}: particiones no válidas.")

    if not df["region"].isin(REGIONS).all():
        raise ValueError(f"{filename}: regiones no válidas.")

    if not df["label"].isin(["0", "1"]).all():
        raise ValueError(f"{filename}: etiquetas no válidas.")

    unique_key = "study_id" if unit == "studies" else "image_path"

    if df[unique_key].duplicated().any():
        raise ValueError(
            f"{filename}: valores duplicados en {unique_key}."
        )

    combinations = pd.MultiIndex.from_product(
        [["train", "valid"], REGIONS],
        names=["partition", "region"],
    )

    counts = df.groupby(["partition", "region"]).size()

    if counts.reindex(combinations, fill_value=0).eq(0).any():
        raise ValueError(
            f"{filename}: falta alguna región en train o valid."
        )

    df["label"] = df["label"].astype(int)

    return df


def summarize(df: pd.DataFrame):
    """Genera composición regional y distribución de etiquetas."""
    counts = (
        df.groupby(["region", "partition"])
        .size()
        .unstack("partition")
        .reindex(index=REGIONS, columns=["train", "valid"])
    )

    percentages = counts.div(counts.sum(axis=0), axis=1) * 100

    composition = pd.DataFrame(
        {
            "n_train": counts["train"],
            "pct_train": percentages["train"],
            "n_valid": counts["valid"],
            "pct_valid": percentages["valid"],
        }
    )

    composition.index.name = "region"

    label_counts = (
        df.groupby(["region", "partition", "label"])
        .size()
        .unstack("label", fill_value=0)
        .reindex(columns=[0, 1], fill_value=0)
    )

    positive_pct = (
        label_counts[1]
        / label_counts.sum(axis=1)
        * 100
    ).unstack("partition")

    labels = pd.DataFrame(index=REGIONS)
    labels.index.name = "region"

    for partition in ("train", "valid"):
        by_region = label_counts.xs(
            partition, level="partition"
        ).reindex(REGIONS)

        labels[f"n_negative_{partition}"] = by_region[0]
        labels[f"n_positive_{partition}"] = by_region[1]
        labels[f"pct_positive_{partition}"] = positive_pct[partition]

    labels["difference_pp_valid_minus_train"] = (
        labels["pct_positive_valid"]
        - labels["pct_positive_train"]
    )

    # La fila GLOBAL se calcula desde todos los registros,
    # no promediando los porcentajes de las regiones.
    global_counts = (
        df.groupby(["partition", "label"])
        .size()
        .unstack("label", fill_value=0)
        .reindex(
            index=["train", "valid"],
            columns=[0, 1],
            fill_value=0,
        )
    )

    for partition in ("train", "valid"):
        n_negative = int(global_counts.loc[partition, 0])
        n_positive = int(global_counts.loc[partition, 1])

        labels.loc["GLOBAL", f"n_negative_{partition}"] = n_negative
        labels.loc["GLOBAL", f"n_positive_{partition}"] = n_positive

        labels.loc["GLOBAL", f"pct_positive_{partition}"] = (
            100 * n_positive / (n_negative + n_positive)
        )

    labels.loc["GLOBAL", "difference_pp_valid_minus_train"] = (
        labels.loc["GLOBAL", "pct_positive_valid"]
        - labels.loc["GLOBAL", "pct_positive_train"]
    )

    count_columns = [
        column for column in labels.columns
        if column.startswith("n_")
    ]

    labels[count_columns] = labels[count_columns].astype(int)

    return composition, labels


def save_figure(
    data: pd.DataFrame,
    title: str,
    ylabel: str,
    filename: str,
    upper_limit=None,
) -> None:
    """Guarda un gráfico de barras agrupadas."""
    plot_data = data.copy()
    plot_data.index = [
        REGION_NAMES[region] for region in plot_data.index
    ]

    ax = plot_data.plot.bar(
        figsize=(10, 5),
        color=["#0072B2", "#E69F00"],
        rot=0,
        width=0.8,
    )

    ax.set_title(title)
    ax.set_xlabel("Región anatómica")
    ax.set_ylabel(ylabel)
    ax.legend(title="Partición")
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.25)

    if upper_limit is not None:
        ax.set_ylim(0, upper_limit)
    else:
        ax.set_ylim(
            0,
            float(plot_data.to_numpy().max()) * 1.2,
        )

    for container in ax.containers:
        ax.bar_label(
            container,
            fmt="%.1f",
            padding=3,
            fontsize=8,
        )

    figure = ax.get_figure()
    figure.tight_layout()

    figure.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(figure)


def main() -> None:
    studies = load_metadata("metadata_studies.csv", "studies")
    images = load_metadata("metadata_images.csv", "images")

    study_composition, study_labels = summarize(studies)
    image_composition, image_labels = summarize(images)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    tables = {
        "studies_region_composition.csv": study_composition,
        "studies_label_distribution.csv": study_labels,
        "images_region_composition.csv": image_composition,
        "images_label_distribution.csv": image_labels,
    }

    for filename, table in tables.items():
        table.reset_index().to_csv(
            OUTPUT_DIR / filename,
            index=False,
            encoding="utf-8",
            float_format="%.4f",
        )

    composition_plot = study_composition[
        ["pct_train", "pct_valid"]
    ].rename(
        columns={
            "pct_train": "train",
            "pct_valid": "valid",
        }
    )

    save_figure(
        composition_plot,
        title="Distribución de estudios por región y partición",
        ylabel="Estudios (% del total de cada partición)",
        filename="studies_region_composition.png",
    )

    labels_plot = study_labels.loc[
        REGIONS,
        ["pct_positive_train", "pct_positive_valid"],
    ].rename(
        columns={
            "pct_positive_train": "train",
            "pct_positive_valid": "valid",
        }
    )

    save_figure(
        labels_plot,
        title="Porcentaje de estudios patológicos por región",
        ylabel="Estudios positivos (% dentro de cada región)",
        filename="studies_positive_percentage.png",
        upper_limit=100,
    )

    print("T5 — Distribución por región y etiqueta")
    print("=" * 80)

    print("\nTabla A: composición regional por estudio")
    print(study_composition.round(2).to_string())

    print("\nTabla B: etiquetas por estudio")
    print(study_labels.round(2).to_string())

    print("\nArchivos generados:")
    for filename in tables:
        print(OUTPUT_DIR / filename)

    print(OUTPUT_DIR / "studies_region_composition.png")
    print(OUTPUT_DIR / "studies_positive_percentage.png")

    print("\nLos porcentajes están expresados entre 0 y 100.")
    print("La diferencia de porcentajes se expresa en puntos porcentuales.")
    print("GLOBAL se calcula directamente desde todos los registros.")


if __name__ == "__main__":
    main()