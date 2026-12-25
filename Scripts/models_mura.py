from torch import nn
from torchvision import models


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


def build_efficientnet(variant):
    ctor, weights = {
        "b0": (models.efficientnet_b0,
               models.EfficientNet_B0_Weights.IMAGENET1K_V1),
        "b3": (models.efficientnet_b3,
               models.EfficientNet_B3_Weights.IMAGENET1K_V1),
    }[variant]
    model = ctor(weights=weights)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, 1)
    return model


def build_vit_b16():
    weights = models.ViT_B_16_Weights.IMAGENET1K_V1
    model = models.vit_b_16(weights=weights)
    model.heads.head = nn.Linear(model.heads.head.in_features, 1)
    return model


def build_swin_t():
    weights = models.Swin_T_Weights.IMAGENET1K_V1
    model = models.swin_t(weights=weights)
    model.head = nn.Linear(model.head.in_features, 1)
    return model


MODEL_NAMES = [
    "simple_cnn",
    "densenet169",
    "efficientnet_b0",
    "efficientnet_b3",
    "vit_b16",
    "swin_t",
]


def build_model(name):
    if name == "simple_cnn":
        return SimpleCNN()
    if name == "densenet169":
        return build_densenet169()
    if name == "efficientnet_b0":
        return build_efficientnet("b0")
    if name == "efficientnet_b3":
        return build_efficientnet("b3")
    if name == "vit_b16":
        return build_vit_b16()
    if name == "swin_t":
        return build_swin_t()
    raise ValueError(f"Modelo desconocido: {name}")