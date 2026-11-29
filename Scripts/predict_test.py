"""
Genera probabilidades en test_final para un modelo ya entrenado.

No calcula metricas, no elige umbral y no modifica los checkpoints.
Guarda una fila por imagen con la probabilidad predicha.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader

from mura_dataset import (
    IMAGE_ROOT,
    MURADataset,
    build_evaluation_transform,
)
from models_mura import build_model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(2026)

    manifest = pd.read_csv(args.manifest, dtype=str, keep_default_na=False)
    dataset = MURADataset(
        manifest_path=args.manifest,
        image_root=IMAGE_ROOT,
        transform=build_evaluation_transform(),
    )

    loader = DataLoader(
        dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.workers,
        pin_memory=True,
    )

    model = build_model(args.model).to(device)
    checkpoint = torch.load(args.checkpoint, map_location=device)

    if isinstance(checkpoint, dict) and "model_state" in checkpoint:
        state_dict = checkpoint["model_state"]
    else:
        state_dict = checkpoint

    model.load_state_dict(state_dict)
    model.eval()

    probabilities = []

    with torch.no_grad():
        for images, _labels in loader:
            images = images.to(device, non_blocking=True)
            logits = model(images)
            probabilities.append(torch.sigmoid(logits).cpu().numpy())

    probabilities = np.concatenate(probabilities).ravel()

    if len(probabilities) != len(manifest):
        raise RuntimeError(
            f"Desajuste entre predicciones ({len(probabilities)}) "
            f"y filas del manifiesto ({len(manifest)})"
        )

    output = manifest.copy()
    output["predicted_probability"] = probabilities

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False)

    summary = {
        "model": args.model,
        "checkpoint": args.checkpoint,
        "manifest": args.manifest,
        "n_images": len(output),
        "output": str(output_path),
    }

    summary_path = output_path.with_suffix(".summary.json")
    with open(summary_path, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()