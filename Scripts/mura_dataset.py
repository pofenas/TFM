"""
Puntos 31 y 32: dataset de PyTorch con conversión a RGB y
redimensionado proporcional con relleno.

Las imágenes originales no se modifican. La conversión a RGB y el
redimensionado se aplican al cargar cada imagen.

Las rutas de imagen del CSV son relativas a la raíz del proyecto.
Los scripts se ejecutan desde la carpeta Scripts.
"""


from pathlib import Path

import pandas as pd
from PIL import Image
from torch.utils.data import Dataset
from torchvision import transforms


SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent

DATA_DIR = PROJECT_DIR / "Data"
SPLIT_DIR = DATA_DIR / "splits_v5_perceptual_deduplicated"

IMAGE_ROOT = PROJECT_DIR

IMAGE_SIZE = 224


class ResizeWithPadding:
    """Redimensiona preservando la relación de aspecto y añade relleno.

    El lado mayor se ajusta a `size`. Después se añade relleno negro
    hasta alcanzar exactamente `size` x `size`.
    """

    def __init__(self, size=IMAGE_SIZE, fill=0):
        self.size = size
        self.fill = fill

    def __call__(self, image):
        width, height = image.size

        scale = self.size / max(width, height)

        new_width = round(width * scale)
        new_height = round(height * scale)

        resized_image = image.resize(
            (new_width, new_height),
            resample=Image.Resampling.BILINEAR,
        )

        left = (self.size - new_width) // 2
        top = (self.size - new_height) // 2

        right = self.size - new_width - left
        bottom = self.size - new_height - top

        padded_image = transforms.functional.pad(
            resized_image,
            padding=(left, top, right, bottom),
            fill=self.fill,
        )

        return padded_image


class MURADataset(Dataset):
    """Dataset de imágenes MURA con conversión a RGB al vuelo."""

    def __init__(
        self,
        manifest_path,
        image_root=IMAGE_ROOT,
        transform=None,
    ):
        self.manifest_path = Path(manifest_path)
        self.image_root = Path(image_root)
        self.transform = transform

        self.data = pd.read_csv(
            self.manifest_path,
            dtype=str,
            keep_default_na=False,
        )

        required_columns = [
            "image_path",
            "label",
            "region",
            "partition",
        ]

        missing = [
            column for column in required_columns
            if column not in self.data.columns
        ]

        if missing:
            raise ValueError(
                f"El manifiesto no contiene las columnas necesarias: {missing}"
            )

        self.image_paths = self.data["image_path"].tolist()
        self.labels = self.data["label"].astype(int).tolist()

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        relative_path = self.image_paths[index]
        image_path = self.image_root / relative_path

        image = Image.open(image_path)
        image = image.convert("RGB")

        if self.transform is not None:
            image = self.transform(image)

        return image, self.labels[index]


class NormalizePerImage:
    """Normaliza cada imagen usando su propia media y desviación estándar."""

    def __call__(self, tensor):
        mean = tensor.mean()
        std = tensor.std()

        if std == 0:
            return tensor - mean

        return (tensor - mean) / std

def build_training_transform():
    """Transformaciones de aumento para el conjunto de entrenamiento interno."""

    return transforms.Compose(
        [
            ResizeWithPadding(IMAGE_SIZE),
            transforms.RandomAffine(
                degrees=10,
                translate=(0.05, 0.05),
                scale=(0.95, 1.05),
                fill=0,
            ),
            transforms.ColorJitter(
                brightness=0.1,
                contrast=0.1,
            ),
            transforms.ToTensor(),
            NormalizePerImage(),
        ]
    )
def build_evaluation_transform():
    """Transformaciones para validación interna y test final."""

    return transforms.Compose(
        [
            ResizeWithPadding(IMAGE_SIZE),
            transforms.ToTensor(),
            NormalizePerImage(),
        ]
    )