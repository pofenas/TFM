import json
import platform
import random
import subprocess
import time
from datetime import datetime

import numpy as np
import pandas as pd
import torch
import torchvision
from torch import nn
from torch.utils.data import DataLoader
from torchvision import models

from mura_dataset import (
    MURADataset,
    PROJECT_DIR,
    SPLIT_DIR,
    build_training_transform,
    build_evaluation_transform,
)

SEED = 2026
N_TRAIN = 500
N_VAL = 100
BATCH_SIZE = 16
EPOCHS = 2
LEARNING_RATE = 1e-4
NUM_WORKERS = 4

OUT_DIR = PROJECT_DIR / "Results" / "pilot_runpod"
CKPT_DIR = PROJECT_DIR / "checkpoints"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CKPT_DIR.mkdir(parents=True, exist_ok=True)


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def run_command(command):
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout + result.stderr


def save_environment_info(device):
    info = {
        "date": datetime.now().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "torch": torch.__version__,
        "torchvision": torchvision.__version__,
        "cuda_torch": torch.version.cuda,
        "cudnn": torch.backends.cudnn.version(),
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "gpu_name": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
        "gpu_memory_mib": (
            round(torch.cuda.get_device_properties(0).total_memory / 2**20)
            if device.type == "cuda" else None
        ),
    }
    (OUT_DIR / "environment.json").write_text(json.dumps(info, indent=2))
    (OUT_DIR / "nvidia_smi.txt").write_text(run_command(["nvidia-smi"]))
    (OUT_DIR / "pip_freeze.txt").write_text(run_command(["pip", "freeze"]))
    return info


def make_subset(manifest_name, n, out_name):
    df = pd.read_csv(
        SPLIT_DIR / manifest_name, dtype=str, keep_default_na=False
    )
    subset = df.sample(n=n, random_state=SEED)
    path = OUT_DIR / out_name
    subset.to_csv(path, index=False)
    return path


class SimpleCNN(nn.Module):
    def __init__(self):
        super().__init__()

        def block(c_in, c_out):
            return nn.Sequential(
                nn.Conv2d(c_in, c_out, kernel_size=3, padding=1),
                nn.BatchNorm2d(c_out),
                nn.ReLU(inplace=True),
                nn.MaxPool2d(2),
            )

        self.features = nn.Sequential(
            block(3, 16), block(16, 32), block(32, 64), block(64, 128)
        )
        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(128, 64),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(64, 1),
        )

    def forward(self, x):
        return self.classifier(self.features(x))


def build_densenet169():
    weights = models.DenseNet169_Weights.IMAGENET1K_V1
    model = models.densenet169(weights=weights)
    model.classifier = nn.Linear(model.classifier.in_features, 1)
    return model


def evaluate(model, loader, criterion, device):
    model.eval()
    total_loss, correct, n = 0.0, 0, 0
    with torch.no_grad():
        for x, y in loader:
            x = x.to(device, non_blocking=True)
            y = y.float().unsqueeze(1).to(device, non_blocking=True)
            logits = model(x)
            total_loss += criterion(logits, y).item() * x.size(0)
            pred = (torch.sigmoid(logits) >= 0.5).float()
            correct += (pred == y).sum().item()
            n += x.size(0)
    return total_loss / n, correct / n


def run_experiment(name, model, train_loader, val_loader, device):
    model = model.to(device)
    criterion = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    rows = []

    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()

    for epoch in range(1, EPOCHS + 1):
        start = time.time()
        model.train()
        running, n = 0.0, 0

        for x, y in train_loader:
            x = x.to(device, non_blocking=True)
            y = y.float().unsqueeze(1).to(device, non_blocking=True)
            optimizer.zero_grad()
            loss = criterion(model(x), y)
            loss.backward()
            optimizer.step()
            running += loss.item() * x.size(0)
            n += x.size(0)

        train_loss = running / n
        val_loss, val_acc = evaluate(model, val_loader, criterion, device)
        if device.type == "cuda":
            torch.cuda.synchronize()
        elapsed = time.time() - start
        peak_mib = (
            torch.cuda.max_memory_allocated() / 2**20
            if device.type == "cuda" else 0.0
        )

        row = {
            "model": name,
            "epoch": epoch,
            "train_loss": round(train_loss, 4),
            "val_loss": round(val_loss, 4),
            "val_accuracy_at_0.5": round(val_acc, 4),
            "epoch_seconds": round(elapsed, 1),
            "peak_gpu_memory_mib": round(peak_mib),
        }
        rows.append(row)
        print(row, flush=True)

    torch.save(
        {"model_state": model.state_dict(), "epochs": EPOCHS, "seed": SEED},
        CKPT_DIR / f"pilot_{name}.pt",
    )
    return rows


def main():
    set_seed(SEED)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    env = save_environment_info(device)
    print(env, flush=True)

    train_csv = make_subset(
        "train_internal_images.csv", N_TRAIN, "pilot_train_subset.csv"
    )
    val_csv = make_subset(
        "val_internal_images.csv", N_VAL, "pilot_val_subset.csv"
    )

    train_ds = MURADataset(train_csv, transform=build_training_transform())
    val_ds = MURADataset(val_csv, transform=build_evaluation_transform())

    generator = torch.Generator().manual_seed(SEED)
    train_loader = DataLoader(
        train_ds, batch_size=BATCH_SIZE, shuffle=True, generator=generator,
        num_workers=NUM_WORKERS, pin_memory=True,
    )
    val_loader = DataLoader(
        val_ds, batch_size=BATCH_SIZE, shuffle=False,
        num_workers=NUM_WORKERS, pin_memory=True,
    )

    config = {
        "seed": SEED, "n_train": N_TRAIN, "n_val": N_VAL,
        "batch_size": BATCH_SIZE, "epochs": EPOCHS,
        "learning_rate": LEARNING_RATE, "optimizer": "Adam",
        "loss": "BCEWithLogitsLoss", "num_workers": NUM_WORKERS,
    }
    (OUT_DIR / "pilot_config.json").write_text(json.dumps(config, indent=2))

    all_rows = []
    for name, builder in [
        ("simple_cnn", SimpleCNN),
        ("densenet169", build_densenet169),
    ]:
        set_seed(SEED)
        all_rows += run_experiment(
            name, builder(), train_loader, val_loader, device
        )

    pd.DataFrame(all_rows).to_csv(OUT_DIR / "pilot_metrics.csv", index=False)
    print("Prueba piloto completada. Resultados en:", OUT_DIR)


if __name__ == "__main__":
    main()