import argparse
import json
import random
import time
from datetime import datetime

import numpy as np
import pandas as pd
import torch
import torchvision
from torch import nn
from torch.utils.data import DataLoader

from models_mura import build_model, MODEL_NAMES
from mura_dataset import (
    MURADataset,
    PROJECT_DIR,
    SPLIT_DIR,
    build_training_transform,
    build_evaluation_transform,
)


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True, choices=MODEL_NAMES)
    p.add_argument("--epochs", type=int, default=30)
    p.add_argument("--patience", type=int, default=5)
    p.add_argument("--batch-size", type=int, default=64)
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--seed", type=int, default=2026)
    return p.parse_args()


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)

def next_run_name(base_dir, name, ckpt_dir):
    candidate, i = name, 0
    while (base_dir / candidate).exists() or (
        ckpt_dir / f"{candidate}_best.pt"
    ).exists():
        i += 1
        candidate = f"{name}-{i}"
    return candidate
def auroc(y_true, scores):
    y = np.asarray(y_true).astype(int)
    ranks = pd.Series(scores).rank(method="average").to_numpy()
    n_pos = int(y.sum())
    n_neg = len(y) - n_pos
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    return (ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def train_one_epoch(model, loader, criterion, optimizer, device):
    model.train()
    total, n = 0.0, 0
    for x, y in loader:
        x = x.to(device, non_blocking=True)
        y = y.float().unsqueeze(1).to(device, non_blocking=True)
        optimizer.zero_grad()
        loss = criterion(model(x), y)
        loss.backward()
        optimizer.step()
        total += loss.item() * x.size(0)
        n += x.size(0)
    return total / n


def predict(model, loader, criterion, device):
    model.eval()
    total, n = 0.0, 0
    probs = []
    with torch.no_grad():
        for x, y in loader:
            x = x.to(device, non_blocking=True)
            yy = y.float().unsqueeze(1).to(device, non_blocking=True)
            logits = model(x)
            total += criterion(logits, yy).item() * x.size(0)
            n += x.size(0)
            probs.append(torch.sigmoid(logits).squeeze(1).cpu().numpy())
    return total / n, np.concatenate(probs)


def study_level(val_df, probs):
    df = val_df[["study_key", "label"]].copy()
    df["label"] = df["label"].astype(int)
    df["prob"] = probs
    grouped = df.groupby("study_key").agg(
        prob=("prob", "mean"), label=("label", "first")
    )
    return grouped["label"].to_numpy(), grouped["prob"].to_numpy()


def save_curves(metrics, run_dir):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib no disponible: se omiten las curvas.")
        return
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(metrics["epoch"], metrics["train_loss"], label="train")
    axes[0].plot(metrics["epoch"], metrics["val_loss"], label="val_internal")
    axes[0].set_xlabel("Época")
    axes[0].set_ylabel("Pérdida")
    axes[0].legend()
    axes[1].plot(metrics["epoch"], metrics["val_auroc_image"], label="imagen")
    axes[1].plot(metrics["epoch"], metrics["val_auroc_study"], label="estudio")
    axes[1].set_xlabel("Época")
    axes[1].set_ylabel("AUROC en val_internal")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(run_dir / "training_curves.png", dpi=150)
    plt.close(fig)


def main():
    args = parse_args()
    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    results_dir = PROJECT_DIR / "Results" / "training"
    ckpt_dir = PROJECT_DIR / "checkpoints"
    run_name = next_run_name(results_dir, args.model, ckpt_dir)
    run_dir = results_dir / run_name
    run_dir.mkdir(parents=True, exist_ok=False)
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    print(f"Ejecución: {run_name}", flush=True)

    train_ds = MURADataset(
        SPLIT_DIR / "train_internal_images.csv",
        transform=build_training_transform(),
    )
    val_ds = MURADataset(
        SPLIT_DIR / "val_internal_images.csv",
        transform=build_evaluation_transform(),
    )

    generator = torch.Generator().manual_seed(args.seed)
    train_loader = DataLoader(
        train_ds, batch_size=args.batch_size, shuffle=True,
        generator=generator, num_workers=args.workers,
        pin_memory=True, persistent_workers=args.workers > 0,
    )
    val_loader = DataLoader(
        val_ds, batch_size=args.batch_size, shuffle=False,
        num_workers=args.workers, pin_memory=True,
        persistent_workers=args.workers > 0,
    )

    model = build_model(args.model).to(device)
    criterion = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=2
    )

    config = {
        **vars(args),
        "run_name": run_name,
        "optimizer": "Adam",
        "loss": "BCEWithLogitsLoss",
        "monitor": "val_auroc_study (media de probabilidades por estudio)",
        "scheduler": "ReduceLROnPlateau(mode=max, factor=0.5, patience=2)",
        "n_train_images": len(train_ds),
        "n_val_images": len(val_ds),
        "torch": torch.__version__,
        "torchvision": torchvision.__version__,
        "gpu": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
        "started_at": datetime.now().isoformat(timespec="seconds"),
    }
    (run_dir / "config.json").write_text(json.dumps(config, indent=2))
    print(config, flush=True)

    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()

    rows = []
    best_auc, best_epoch, bad_epochs = -1.0, 0, 0
    start_all = time.time()
    stop_reason = "max_epochs"

    for epoch in range(1, args.epochs + 1):
        start = time.time()
        train_loss = train_one_epoch(
            model, train_loader, criterion, optimizer, device
        )
        val_loss, probs = predict(model, val_loader, criterion, device)

        y_img = val_ds.data["label"].astype(int).to_numpy()
        auc_img = auroc(y_img, probs)
        y_std, p_std = study_level(val_ds.data, probs)
        auc_std = auroc(y_std, p_std)

        scheduler.step(auc_std)
        if device.type == "cuda":
            torch.cuda.synchronize()

        row = {
            "epoch": epoch,
            "train_loss": round(train_loss, 5),
            "val_loss": round(val_loss, 5),
            "val_auroc_image": round(auc_img, 5),
            "val_auroc_study": round(auc_std, 5),
            "lr": optimizer.param_groups[0]["lr"],
            "epoch_seconds": round(time.time() - start, 1),
            "peak_gpu_memory_mib": (
                round(torch.cuda.max_memory_allocated() / 2**20)
                if device.type == "cuda" else 0
            ),
        }
        rows.append(row)
        print(row, flush=True)
        pd.DataFrame(rows).to_csv(run_dir / "metrics_by_epoch.csv", index=False)

        if auc_std > best_auc + 1e-4:
            best_auc, best_epoch, bad_epochs = auc_std, epoch, 0
            torch.save(
                {"model_state": model.state_dict(), "epoch": epoch,
                 "val_auroc_study": auc_std, "config": config},
                ckpt_dir / f"{run_name}_best.pt",
            )
            preds = val_ds.data[
                ["study_key", "patient_id", "region", "label", "image_path"]
            ].copy()
            preds["prob"] = probs
            preds.to_csv(run_dir / "val_predictions_best.csv", index=False)
        else:
            bad_epochs += 1
            if bad_epochs >= args.patience:
                stop_reason = "early_stopping"
                break

        torch.save(
            {"model_state": model.state_dict(), "epoch": epoch},
            ckpt_dir / f"{run_name}_last.pt",
        )

    summary = {
        "best_epoch": best_epoch,
        "best_val_auroc_study": round(best_auc, 5),
        "epochs_run": len(rows),
        "stop_reason": stop_reason,
        "total_seconds": round(time.time() - start_all, 1),
        "finished_at": datetime.now().isoformat(timespec="seconds"),
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    save_curves(pd.DataFrame(rows), run_dir)
    print(summary, flush=True)


if __name__ == "__main__":
    main()