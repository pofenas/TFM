import json, subprocess, sys
from pathlib import Path

MODELS = ["simple_cnn", "densenet169", "efficientnet_b0",
          "efficientnet_b3", "vit_b16", "swin_t"]
R = Path("../Results")
P = R / "predictions"

def run(*args):
    subprocess.run([sys.executable, *map(str, args)], check=True,
                   stdout=subprocess.DEVNULL)

for m in MODELS:
    val = R / "training" / m / "val_predictions_best.csv"
    candidates = [P / f"{m}_test_final.csv", P / f"test_final_{m}.csv"]
    test = next((c for c in candidates if c.exists()), candidates[0])
    if not (val.exists() and test.exists()):
        print(f"[SALTO] {m}: faltan CSV en {P}")
        continue
    print(f"== {m}")
    run("select_threshold.py", "--predictions", val,
        "--output-prefix", R / "thresholds" / m)
    thr = json.loads((R / "thresholds" / f"{m}.selected_threshold.json")
                     .read_text())["selected_threshold"]
    for part, f in (("val_internal", val), ("test_final", test)):
        run("evaluate_models.py", "--predictions", f,
            "--output", R / "evaluation" / f"{m}_{part}_metrics.json")
        run("bootstrap_metrics.py", "--predictions", f, "--partition", part,
            "--model", m, "--output", R / "bootstrap" / f"{m}_{part}.json")
        run("evaluate_by_region.py", "--predictions", f,
            "--output", R / "region" / f"{m}_{part}.json")
    run("apply_threshold.py", "--predictions", test, "--threshold", thr,
        "--output-prefix", R / "test_final" / m, "--title", m)
print("Hecho")