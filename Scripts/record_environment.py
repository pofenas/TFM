import csv
import hashlib
import json
import platform
import re
import subprocess
import sys
from datetime import datetime
from importlib import metadata
from pathlib import Path

SCRIPTS = Path(".").resolve()
ROOT = SCRIPTS.parent
OUT = ROOT / "Results" / "final" / "reproducibility"
OUT.mkdir(parents=True, exist_ok=True)

PACKAGES = ["torch", "torchvision", "timm", "numpy", "pandas", "scipy",
            "scikit-learn", "matplotlib", "pillow", "imagehash", "tqdm"]
SEED_PATTERN = re.compile(
    r"seed|manual_seed|random_state|default_rng|RandomState|deterministic|benchmark",
    re.IGNORECASE)


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, timeout=60)
        return (r.stdout or r.stderr).strip()
    except Exception as e:
        return f"no disponible: {e}"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def package_version(name):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return "no instalado"


env = {
    "fecha_registro": datetime.now().isoformat(timespec="seconds"),
    "python": sys.version,
    "ejecutable": sys.executable,
    "sistema": platform.platform(),
    "procesador": platform.processor(),
    "paquetes": {p: package_version(p) for p in PACKAGES},
    "nvidia_smi": run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total",
                       "--format=csv"]),
}
try:
    import torch
    env["torch_cuda"] = torch.version.cuda
    env["torch_cudnn"] = torch.backends.cudnn.version()
    env["cuda_disponible"] = torch.cuda.is_available()
    env["gpus"] = [torch.cuda.get_device_name(i)
                   for i in range(torch.cuda.device_count())]
except Exception as e:
    env["torch_error"] = str(e)
(OUT / "environment.json").write_text(json.dumps(env, indent=2, ensure_ascii=False),
                                      encoding="utf-8")
(OUT / "requirements_frozen.txt").write_text(
    run([sys.executable, "-m", "pip", "freeze"]) + "\n", encoding="utf-8")

seed_rows = []
for f in sorted(SCRIPTS.glob("*.py")):
    for i, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        if SEED_PATTERN.search(line):
            seed_rows.append({"origen": f.name, "linea": i, "texto": line.strip()})


def find_seed_keys(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}" if path else k
            if "seed" in k.lower():
                yield p, v
            yield from find_seed_keys(v, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from find_seed_keys(v, f"{path}[{i}]")


for f in sorted((ROOT / "Results").rglob("*.json")):
    if OUT in f.parents:
        continue
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        continue
    for key, val in find_seed_keys(data):
        seed_rows.append({"origen": str(f.relative_to(ROOT)), "linea": key,
                          "texto": str(val)})
with open(OUT / "seeds_found.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["origen", "linea", "texto"])
    w.writeheader()
    w.writerows(seed_rows)

with open(OUT / "scripts_sha256.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["script", "sha256", "modificado"])
    for f in sorted(SCRIPTS.glob("*.py")):
        w.writerow([f.name, sha256(f),
                    datetime.fromtimestamp(f.stat().st_mtime).isoformat(timespec="seconds")])

git_lines = [
    "commit: " + run(["git", "rev-parse", "HEAD"]),
    "rama: " + run(["git", "rev-parse", "--abbrev-ref", "HEAD"]),
    "remotos:\n" + run(["git", "remote", "-v"]),
    "cambios sin confirmar:\n" + run(["git", "status", "--porcelain"]),
]
(OUT / "git_info.txt").write_text("\n".join(git_lines) + "\n", encoding="utf-8")

print("Paquetes:")
for k, v in env["paquetes"].items():
    print(f"  {k}: {v}")
print("Python:", sys.version.split()[0], "| CUDA torch:", env.get("torch_cuda"),
      "| GPU:", env.get("gpus"))
print(f"Lineas con semilla/determinismo encontradas: {len(seed_rows)}")
print(f"Escrito en {OUT}")