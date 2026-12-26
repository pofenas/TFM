#!/usr/bin/env python3
"""Resumen por particion de splits_v3, v4 y v5 y diferencias entre etapas."""
import sys, json
from pathlib import Path
import pandas as pd

base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../Data")
dirs = {"v3": base / "splits_v3_filtered",
        "v4": base / "splits_v4_deduplicated",
        "v5": base / "splits_v5_perceptual_deduplicated"}
parts = ["train_internal", "val_internal", "test_final"]
EXT = (".png", ".jpg", ".jpeg")

def study_key(df):
    for c in ("study_key", "study_path"):
        if c in df.columns:
            return df[c].astype(str)
    if "study_id" in df.columns and "patient_id" in df.columns:
        return df["patient_id"].astype(str) + "|" + df["study_id"].astype(str)
    for c in df.columns:
        if "path" in c.lower():
            v = df[c].astype(str)
            if v.str.lower().str.endswith(EXT).all():
                return v.str.replace(r"/[^/]+$", "", regex=True)
            return v
    return None

rows = []
for tag, d in dirs.items():
    for p in parts:
        f = d / f"{p}_images.csv"
        if not f.exists():
            continue
        df = pd.read_csv(f)
        key = study_key(df)
        cpat = next((c for c in df.columns if "patient" in c.lower()), None)
        r = {"etapa": tag, "particion": p, "imagenes": len(df),
             "pacientes": df[cpat].nunique() if cpat else None,
             "estudios": key.nunique() if key is not None else None}
        clab = next((c for c in df.columns if c.lower() in ("label", "study_label", "label_name")), None)
        if key is not None and clab:
            s = pd.DataFrame({"k": key, "l": df[clab].astype(str).str.lower()}).drop_duplicates("k")
            pos = s.l.isin(["1", "positive", "abnormal", "patologico", "patológico"])
            neg = s.l.isin(["0", "negative", "normal"])
            r["estudios_normales"], r["estudios_anormales"] = int(neg.sum()), int(pos.sum())
        rows.append(r)
        if tag == "v3":
            print(f"[{p}] columnas: {list(df.columns)}")
t = pd.DataFrame(rows)
print(t.to_string(index=False))
print("\nTotales por etapa")
print(t.groupby("etapa")[["pacientes", "estudios", "imagenes"]].sum().to_string())
num = [c for c in ["pacientes", "estudios", "imagenes", "estudios_normales", "estudios_anormales"] if c in t.columns]
et = list(t.etapa.unique())
for a_, b_ in zip(et[:-1], et[1:]):
    a = t[t.etapa == a_].set_index("particion")[num]
    b = t[t.etapa == b_].set_index("particion")[num]
    print(f"\nDiferencia {b_} - {a_}")
    print((b - a).to_string())
t.to_csv("resumen_particiones.csv", index=False)