from mura_dataset import (
    MURADataset,
    SPLIT_DIR,
    build_training_transform,
    build_evaluation_transform,
)

manifest = next(SPLIT_DIR.glob("*train_internal*.csv"))
print("Manifiesto:", manifest.name)

train_ds = MURADataset(manifest, transform=build_training_transform())
eval_ds = MURADataset(manifest, transform=build_evaluation_transform())

for i in (0, 1, 2):
    x_train, y = train_ds[i]
    x_eval, _ = eval_ds[i]
    print(
        f"idx={i} label={y} "
        f"train: shape={tuple(x_train.shape)} mean={x_train.mean():.3f} std={x_train.std():.3f} "
        f"min={x_train.min():.2f} max={x_train.max():.2f} | "
        f"eval: shape={tuple(x_eval.shape)} mean={x_eval.mean():.3f} std={x_eval.std():.3f}"
    )