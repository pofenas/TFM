import hashlib
import json
import shutil
from pathlib import Path

import pandas as pd
from PIL import Image

RES = Path("../Results")
FINAL = RES / "final"
DIRS = {"t": FINAL / "tables", "f": FINAL / "figures", "r": FINAL / "review"}
for d in DIRS.values():
    d.mkdir(parents=True, exist_ok=True)

MODELS = ["simple_cnn", "densenet169", "efficientnet_b0",
          "efficientnet_b3", "vit_b16", "swin_t"]

COPIES = [
    ("bootstrap_all/test_final_metrics_ci.csv", "t", "tab_test_metrics_ci.csv", None),
    ("comparison/model_summary_test_final.csv", "t", "tab_model_summary_test.csv", 6),
    ("comparison/pairwise_auroc_test_final.csv", "t", "tab_pairwise_auroc_holm.csv", 15),
    ("false_negatives/fn_by_region.csv", "t", "tab_fn_by_region.csv", None),
    ("false_negatives/region_operating_points.csv", "t", "tab_region_operating_points.csv", None),
    ("false_negatives/persistent_false_negatives.csv", "t", "tab_fn_persistent_new_models.csv", None),
    ("false_negatives/review_false_negatives.csv", "t", "tab_fn_review_6models_min4.csv", 20),
    ("false_negatives/test_final_false_negatives.all_study_predictions.csv", "t",
        "tab_test_study_predictions_cnn_densenet.csv", None),
    ("calibration/calibration_metrics.csv", "t", "tab_calibration_metrics.csv", None),
    ("calibration/operating_point_after_calibration.csv", "t", "tab_calibration_operating_point.csv", 6),
    ("calibration/auroc_invariance_check.csv", "t", "tab_calibration_auroc_invariance.csv", 12),
    ("calibration/reliability_test_final.png", "f", "fig_reliability_test_final.png", None),
    ("calibration/reliability_val_internal.png", "f", "fig_reliability_val_internal.png", None),
    ("false_negatives/review_false_negatives.html", "r", "review_false_negatives_6models_min4.html", None),
]
for m in MODELS:
    COPIES.append((f"training/{m}/training_curves.png", "f", f"fig_training_curves_{m}.png", None))
    COPIES.append((f"test_final/{m}.confusion_matrix.png", "f",
                   f"fig_confusion_matrix_test_{m}.png", None))


def flat(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return pd.json_normalize(data).iloc[0].to_dict()


def save_table(df, name, expected=None):
    df.to_csv(DIRS["t"] / name, index=False)
    if expected is not None and len(df) != expected:
        warnings.append(f"{name}: {len(df)} filas, se esperaban {expected}")


warnings, missing = [], []

for src, kind, name, expected in COPIES:
    s = RES / src
    if not s.exists():
        missing.append(src)
        continue
    shutil.copy2(s, DIRS[kind] / name)
    if name.endswith(".csv") and expected is not None:
        n = len(pd.read_csv(s))
        if n != expected:
            warnings.append(f"{name}: {n} filas, se esperaban {expected}")

builders = {
    "tab_training_summary.csv": lambda: pd.DataFrame(
        [{"model": m, **flat(RES / "training" / m / "summary.json")} for m in MODELS]),
    "tab_training_config.csv": lambda: pd.DataFrame(
        [{"model": m, **flat(RES / "training" / m / "config.json")} for m in MODELS]),
    "tab_training_metrics_by_epoch.csv": lambda: pd.concat(
        [pd.read_csv(RES / "training" / m / "metrics_by_epoch.csv").assign(model=m)
         for m in MODELS], ignore_index=True),
    "tab_thresholds_selected.csv": lambda: pd.DataFrame(
        [{"model": m, **flat(RES / "thresholds" / f"{m}.selected_threshold.json")}
         for m in MODELS]),
    "tab_calibration_temperatures.csv": lambda: pd.DataFrame(
        json.loads((RES / "calibration" / "temperatures.json").read_text())
    ).T.rename_axis("model").reset_index(),
}
for name, fn in builders.items():
    try:
        df = fn()
        save_table(df, name, 6 if name != "tab_training_metrics_by_epoch.csv" else None)
    except Exception as e:
        missing.append(f"{name}: {e}")

rows = []
for p in sorted(FINAL.rglob("*")):
    if not p.is_file() or p.name == "MANIFEST.csv":
        continue
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    info = {"file": str(p.relative_to(FINAL)), "bytes": p.stat().st_size, "sha256": h,
            "rows": "", "cols": "", "width": "", "height": ""}
    if p.suffix == ".csv":
        d = pd.read_csv(p)
        info["rows"], info["cols"] = len(d), d.shape[1]
    elif p.suffix == ".png":
        with Image.open(p) as im:
            info["width"], info["height"] = im.size
    rows.append(info)
pd.DataFrame(rows).to_csv(FINAL / "MANIFEST.csv", index=False)

print(f"Archivos en final/: {len(rows)}")
print("Faltan o fallan:", missing if missing else "ninguno")
print("Avisos de filas:", warnings if warnings else "ninguno")