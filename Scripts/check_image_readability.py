#!/usr/bin/env python3

from pathlib import Path

from PIL import Image, ImageFile


SCRIPT_DIR = Path(__file__).resolve().parent
MURA_DIR = SCRIPT_DIR.parent / "Data" / "MURA-v1.1_files"

# No permitir que se acepten imágenes truncadas.
ImageFile.LOAD_TRUNCATED_IMAGES = False


def main() -> None:
    total_checked = 0
    total_errors = 0

    for partition in ("train", "valid"):
        list_path = MURA_DIR / f"{partition}_image_paths.csv"

        with list_path.open("r", encoding="utf-8-sig") as handle:
            routes = [line.strip() for line in handle if line.strip()]

        checked = 0
        errors = 0

        print(f"\nPartición: {partition} — {len(routes)} imágenes", flush=True)

        for route in routes:
            relative_path = route.removeprefix("MURA-v1.1/")
            image_path = MURA_DIR / relative_path

            try:
                with Image.open(image_path) as image:
                    image.verify()

                with Image.open(image_path) as image:
                    image.load()

                    if image.width <= 0 or image.height <= 0:
                        raise ValueError("Dimensiones no válidas")

            except Exception as error:
                errors += 1
                print(
                    f"ERROR | {route} | "
                    f"{type(error).__name__}: {error}",
                    flush=True,
                )

            checked += 1

            if checked % 1000 == 0:
                print(
                    f"  Comprobadas: {checked}/{len(routes)} | "
                    f"Errores: {errors}",
                    flush=True,
                )

        total_checked += checked
        total_errors += errors

        print(
            f"Resultado {partition}: "
            f"comprobadas={checked}, "
            f"legibles={checked - errors}, "
            f"errores={errors}",
            flush=True,
        )

    print("\nResumen global")
    print("-" * 60)
    print(f"Imágenes comprobadas: {total_checked}")
    print(f"Imágenes legibles: {total_checked - total_errors}")
    print(f"Imágenes con error: {total_errors}")


if __name__ == "__main__":
    main()