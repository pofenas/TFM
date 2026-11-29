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


def build_model(name):
    if name == "simple_cnn":
        return SimpleCNN()
    if name == "densenet169":
        return build_densenet169()
    raise ValueError(f"Modelo desconocido: {name}")