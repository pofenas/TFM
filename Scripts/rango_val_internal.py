import os
import pandas as pd

raiz = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
d = os.path.join(raiz, "Data", "splits_v5_perceptual_deduplicated")

partes = []
for nombre in ["train_internal", "val_internal"]:
    x = pd.read_csv(os.path.join(d, nombre + "_images.csv"))
    x["particion"] = nombre
    partes.append(x)
df = pd.concat(partes, ignore_index=True)
print("Columnas:", list(df.columns))
print("Imagenes:", len(df))

def pick(options):
    for c in options:
        if c in df.columns:
            return c

est = pick(["study_key", "study_id", "study"])
reg = pick(["region", "body_part", "anatomical_region", "body_region"])
lab = pick(["label", "study_label", "label_name", "abnormal"])
print("Detectadas (estudio, region, etiqueta):", est, reg, lab)
if None in (est, reg, lab):
    raise SystemExit("Faltan columnas: pega aqui la lista de columnas")

e = df.drop_duplicates(est)
print("Estudios totales:", len(e), "| en val_internal:", int((e["particion"] == "val_internal").sum()))

g = e.groupby([reg, lab])["particion"].agg(
    n="size", n_val=lambda s: (s == "val_internal").sum()
)
g["pct_val"] = 100 * g["n_val"] / g["n"]
print(g.round(2).to_string())
mn, mx = g["pct_val"].min(), g["pct_val"].max()
print("MIN =", f"{mn:.2f}".replace(".", ","), " MAX =", f"{mx:.2f}".replace(".", ","))