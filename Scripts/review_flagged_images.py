"""
Revisión visual individual de imágenes con alertas automáticas.

Entrada:
    Results/T6_image_audit/image_content_metrics.csv

Salida:
    Results/T6_image_audit/image_visual_review.csv

No modifica imágenes originales ni el CSV de métricas.
"""

from pathlib import Path
from datetime import datetime
import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "Data" / "MURA-v1.1_files"
AUDIT_DIR = ROOT / "Results" / "T6_image_audit"

METRICS_PATH = AUDIT_DIR / "image_content_metrics.csv"
REVIEW_PATH = AUDIT_DIR / "image_visual_review.csv"

REVIEW_COLUMNS = {
    "review_status": "pending",
    "visual_finding": "",
    "review_notes": "",
    "decision": "",
    "reviewed_at": "",
}

FINDINGS = {
    "1": "no_relevant_issue",
    "2": "very_dark_anatomy_visible",
    "3": "anatomy_visible_only_after_adjustment",
    "4": "apparently_empty",
    "5": "other",
    "6": "uncertain",
}

DECISIONS = {
    "1": "retain",
    "2": "pending_decision",
    "3": "propose_exclusion",
}


def save_review(df):
    """Guarda mediante un archivo temporal para evitar escrituras parciales."""
    temporary_path = REVIEW_PATH.with_suffix(".tmp")
    df.to_csv(temporary_path, index=False, encoding="utf-8-sig")
    os.replace(temporary_path, REVIEW_PATH)


def validate_table(df, source):
    required = {"image_path", "flags"}

    missing = required - set(df.columns)
    if missing:
        raise ValueError(
            f"Faltan columnas en {source}: {sorted(missing)}"
        )

    if df["image_path"].str.strip().eq("").any():
        raise ValueError(f"Hay rutas vacías en {source}.")

    if df["image_path"].duplicated().any():
        raise ValueError(f"Hay rutas duplicadas en {source}.")


def load_or_create_review():
    if not METRICS_PATH.exists():
        raise FileNotFoundError(
            f"No se encuentra el CSV de métricas:\n{METRICS_PATH}"
        )

    metrics = pd.read_csv(
        METRICS_PATH,
        dtype=str,
        keep_default_na=False,
    )
    validate_table(metrics, METRICS_PATH.name)

    candidates = metrics.loc[
        metrics["flags"].str.strip().ne("")
    ].copy()

    candidates.reset_index(drop=True, inplace=True)

    if REVIEW_PATH.exists():
        review = pd.read_csv(
            REVIEW_PATH,
            dtype=str,
            keep_default_na=False,
        )
        validate_table(review, REVIEW_PATH.name)

        missing = set(REVIEW_COLUMNS) - set(review.columns)
        if missing:
            raise ValueError(
                "El CSV de revisión existente no tiene todas las columnas "
                f"esperadas: {sorted(missing)}"
            )

        if set(review["image_path"]) != set(candidates["image_path"]):
            raise ValueError(
                "Las imágenes del CSV de revisión no coinciden con las "
                "alertas actuales. No se sobrescribirá el archivo. "
                "Comprueba si has vuelto a generar las métricas."
            )

        valid_statuses = {"pending", "reviewed"}
        if not review["review_status"].isin(valid_statuses).all():
            raise ValueError(
                "review_status solo puede contener 'pending' o 'reviewed'."
            )

        print(f"Se reanuda la revisión existente:\n{REVIEW_PATH}")
        return review

    for column, default in REVIEW_COLUMNS.items():
        candidates[column] = default

    save_review(candidates)
    print(f"Archivo de revisión creado:\n{REVIEW_PATH}")

    return candidates


def show_image(row, position, total):
    relative_path = Path(row["image_path"])

    if relative_path.is_absolute() or ".." in relative_path.parts:
        raise ValueError("La ruta de imagen no es relativa o no es segura.")

    image_path = DATA_DIR / relative_path

    with Image.open(image_path) as image:
        image.load()
        original = image.copy()
        gray = np.asarray(image.convert("L"), dtype=np.uint8)

    low = int(gray.min())
    high = int(gray.max())

    if high > low:
        adjusted = (
            (gray.astype(np.float32) - low)
            * 255.0
            / (high - low)
        )
        adjusted = np.clip(adjusted, 0, 255).astype(np.uint8)
        adjustment_title = (
            f"Vista auxiliar: contraste ajustado\n"
            f"Escala de grises [{low}, {high}] → [0, 255]"
        )
    else:
        adjusted = gray.copy()
        adjustment_title = (
            "Vista auxiliar: imagen constante\n"
            "No se puede ampliar el contraste"
        )

    fig, axes = plt.subplots(1, 2, figsize=(12, 7))

    if original.mode == "L":
        axes[0].imshow(
            np.asarray(original),
            cmap="gray",
            vmin=0,
            vmax=255,
            interpolation="nearest",
        )
    elif original.mode == "RGB":
        axes[0].imshow(
            np.asarray(original),
            interpolation="nearest",
        )
    else:
        plt.close(fig)
        raise ValueError(
            f"Modo no previsto: {original.mode}. "
            "Se requiere revisión específica."
        )

    axes[0].set_title(
        f"Original: sin ajuste de contraste\nModo {original.mode}"
    )

    axes[1].imshow(
        adjusted,
        cmap="gray",
        vmin=0,
        vmax=255,
        interpolation="nearest",
    )
    axes[1].set_title(adjustment_title)

    for ax in axes:
        ax.axis("off")

    fig.suptitle(
        f"Imagen {position}/{total}\n"
        f"{row['image_path']}\n"
        f"Alertas: {row['flags']}",
        fontsize=10,
    )

    fig.text(
        0.5,
        0.02,
        "Cierra esta ventana para registrar la revisión en la terminal.",
        ha="center",
        fontsize=10,
    )

    fig.tight_layout(rect=[0, 0.05, 1, 0.86])

    try:
        plt.show(block=True)
    finally:
        plt.close(fig)


def ask_option(prompt, options):
    while True:
        answer = input(prompt).strip().lower()

        if answer == "q":
            return None

        if answer in options:
            return options[answer]

        print("Opción no válida. Introduce un número de la lista o q.")


def collect_review():
    print("\n¿Qué has observado?")
    print("  1. Sin problema técnico relevante aparente")
    print("  2. Muy oscura, pero se reconoce anatomía en el original")
    print("  3. Solo reconozco anatomía con el contraste ajustado")
    print("  4. Aparentemente vacía o sin anatomía reconocible")
    print("  5. Otro hallazgo")
    print("  6. No puedo decidir")
    print("  q. Salir sin registrar esta imagen")

    finding = ask_option("Resultado [1-6/q]: ", FINDINGS)
    if finding is None:
        return None

    notes = input(
        "Observaciones (Enter para dejar vacío): "
    ).strip()

    print("\n¿Qué decisión propones?")
    print("  1. Conservar")
    print("  2. Dejar pendiente de decisión")
    print("  3. Proponer exclusión, sin eliminar nada")
    print("  q. Salir sin registrar esta imagen")

    decision = ask_option("Decisión [1-3/q]: ", DECISIONS)
    if decision is None:
        return None

    return {
        "review_status": "reviewed",
        "visual_finding": finding,
        "review_notes": notes,
        "decision": decision,
        "reviewed_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
    }


def main():
    review = load_or_create_review()

    total = len(review)
    completed = review["review_status"].eq("reviewed").sum()

    print(f"\nImágenes con alertas: {total}")
    print(f"Revisadas: {completed}")
    print(f"Pendientes: {total - completed}")
    print("No se modificarán imágenes ni etiquetas.")

    if completed == total:
        print("\nNo hay imágenes pendientes.")
        return

    try:
        pending_indices = review.index[
            review["review_status"].eq("pending")
        ].tolist()

        for index in pending_indices:
            row = review.loc[index]

            print("\n" + "-" * 70)
            print(f"Imagen {index + 1}/{total}")
            print(row["image_path"])

            action = input(
                "Enter: abrir imagen | s: dejar pendiente | q: salir: "
            ).strip().lower()

            if action == "q":
                break

            if action == "s":
                continue

            if action != "":
                print("Opción no válida. Se deja pendiente.")
                continue

            try:
                show_image(row, index + 1, total)
            except Exception as exc:
                print(
                    f"No se ha podido mostrar la imagen: "
                    f"{type(exc).__name__}: {exc}"
                )
                print("Se deja pendiente.")
                continue

            annotations = collect_review()
            if annotations is None:
                break

            for column, value in annotations.items():
                review.at[index, column] = value

            save_review(review)
            print("Revisión guardada.")

    except (KeyboardInterrupt, EOFError):
        print(
            "\nSesión interrumpida. Las revisiones ya confirmadas "
            "están guardadas."
        )

    completed = review["review_status"].eq("reviewed").sum()

    print(f"\nRevisadas: {completed}/{total}")
    print(f"Pendientes: {total - completed}")
    print(f"Archivo de revisión:\n{REVIEW_PATH}")


if __name__ == "__main__":
    main()