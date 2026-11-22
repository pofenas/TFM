import os
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_ROOT = Path("/workspace/data")
MURA_ROOT = DATA_ROOT / "MURA-v1.1"
METADATA_DIR = Path("/workspace/metadata")
RESULTS_DIR = Path("/workspace/results")
FIGURES_DIR = RESULTS_DIR / "figures"

METADATA_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

def load_paths(split):
    file = MURA_ROOT / f"{split}_image_paths.csv"
    df = pd.read_csv(file, header=None, names=["relative_path"])
    df["split"] = split
    return df

def extract_metadata(df):
    parts = df["relative_path"].str.split("/", expand=True)
    df["dataset_root"] = parts[0]
    df["body_part"] = parts[2].str.replace("XR_", "", regex=False)
    df["patient_id"] = parts[3].str.replace("patient", "", regex=False)
    df["study_id"] = parts[4]
    df["label"] = parts[4].str.split("_").str[-1]
    df["label_binary"] = df["label"].map({"positive": 1, "negative": 0})
    df["absolute_path"] = df["relative_path"].apply(lambda p: str(DATA_ROOT / p))
    return df

train_df = extract_metadata(load_paths("train"))
valid_df = extract_metadata(load_paths("valid"))
images_df = pd.concat([train_df, valid_df], ignore_index=True)

images_df["file_exists"] = images_df["absolute_path"].apply(os.path.exists)
images_df["duplicate_path"] = images_df.duplicated(subset=["relative_path"], keep=False)

studies_df = (
    images_df.groupby(["split", "body_part", "patient_id", "study_id", "label", "label_binary"], as_index=False)
    .agg(n_images=("relative_path", "count"))
)

images_df.to_csv(METADATA_DIR / "metadata_images.csv", index=False)
studies_df.to_csv(METADATA_DIR / "metadata_studies.csv", index=False)

report = []
report.append("AUDITORÍA DESCRIPTIVA - MURA v1.1")
report.append("=" * 50)
report.append(f"Total imágenes: {len(images_df)}")
report.append(f"Total estudios: {len(studies_df)}")
report.append(f"Total pacientes únicos: {images_df['patient_id'].nunique()}")
report.append(f"Imágenes con archivo existente: {images_df['file_exists'].sum()}")
report.append(f"Imágenes con archivo inexistente: {(~images_df['file_exists']).sum()}")
report.append(f"Rutas duplicadas: {images_df['duplicate_path'].sum()}")
report.append("")

for split in ["train", "valid"]:
    sub = images_df[images_df["split"] == split]
    report.append(f"SPLIT: {split.upper()}")
    report.append(f"Imágenes: {len(sub)}")
    report.append(f"Estudios: {sub[['patient_id', 'study_id']].drop_duplicates().shape[0]}")
    report.append(f"Pacientes: {sub['patient_id'].nunique()}")
    report.append("Recuento por etiqueta:")
    report.append(sub["label"].value_counts().to_string())
    report.append("Proporción por etiqueta:")
    report.append((sub["label"].value_counts(normalize=True) * 100).round(2).to_string())
    report.append("Recuento por región anatómica:")
    report.append(sub["body_part"].value_counts().to_string())
    report.append("")

report.append("IMÁGENES POR SPLIT, REGIÓN Y ETIQUETA")
report.append(
    images_df.groupby(["split", "body_part", "label"]).size().to_string()
)

report_text = "\n".join(report)
with open(RESULTS_DIR / "auditoria_descriptiva_mura.txt", "w") as f:
    f.write(report_text)

print(report_text)

plt.figure(figsize=(10, 5))
sns.countplot(data=images_df, x="body_part", hue="label")
plt.title("Distribución de imágenes por región anatómica y etiqueta")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(FIGURES_DIR / "distribucion_region_etiqueta.png", dpi=300)
plt.close()

plt.figure(figsize=(7, 5))
sns.countplot(data=images_df, x="split", hue="label")
plt.title("Distribución de imágenes por split y etiqueta")
plt.tight_layout()
plt.savefig(FIGURES_DIR / "distribucion_split_etiqueta.png", dpi=300)
plt.close()

print("\nArchivos generados:")
print(METADATA_DIR / "metadata_images.csv")
print(METADATA_DIR / "metadata_studies.csv")
print(RESULTS_DIR / "auditoria_descriptiva_mura.txt")
print(FIGURES_DIR / "distribucion_region_etiqueta.png")
print(FIGURES_DIR / "distribucion_split_etiqueta.png")
PYEOF
