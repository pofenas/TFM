#!/usr/bin/env python3
from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR.parent / "Data"
MURA_DIR = DATA_DIR / "MURA-v1.1_files"

integrity_path = DATA_DIR / "mura_v1_1_checked.csv"
train_path = MURA_DIR / "train_image_paths.csv"
valid_path = MURA_DIR / "valid_image_paths.csv"

integrity = pd.read_csv(integrity_path, dtype=str, keep_default_na=False)
integrity_routes = set(integrity["file_name"].str.strip())

route_rows = []

for path in [train_path, valid_path]:
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            route = line.strip().removeprefix("MURA-v1.1/")
            if route:
                route_rows.append(route)

route_set = set(route_rows)

only_integrity = sorted(integrity_routes - route_set)
only_routes = sorted(route_set - integrity_routes)

print(f"Rutas en integridad: {len(integrity_routes)}")
print(f"Rutas en train + valid: {len(route_set)}")
print(f"Rutas duplicadas en train + valid: {len(route_rows) - len(route_set)}")
print(f"Solo en integridad: {len(only_integrity)}")
print(f"Solo en train + valid: {len(only_routes)}")

if only_integrity:
    print("\nRutas presentes solo en el CSV de integridad:")
    for route in only_integrity:
        print(route)

if only_routes:
    print("\nRutas presentes solo en train o valid:")
    for route in only_routes:
        print(route)