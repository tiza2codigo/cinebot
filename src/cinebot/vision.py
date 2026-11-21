"""Visión de CineBot: adivinar el género de un cartel."""
from functools import cache

import torch
from PIL import Image
from torch import nn
from torchvision import models, transforms

from cinebot.ml import MODELS

CLASSES = ["comedy", "horror", "romance", "scifi"]  # las de ImageFolder
GENRES = {"comedy": "Comedia", "horror": "Terror",
          "romance": "Romance", "scifi": "Ciencia ficción"}
PREPARE = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


@cache
def load_model() -> nn.Module:
    model = models.resnet18()
    model.fc = nn.Linear(512, 4)
    weights = torch.load(MODELS / "posters.pt", map_location="cpu")
    model.load_state_dict(weights)
    return model.eval()


def predict_poster(path) -> tuple[str, float]:
    image = Image.open(path).convert("RGB")
    batch = PREPARE(image).unsqueeze(0)
    with torch.no_grad():
        probs = load_model()(batch).softmax(1)[0]
    best = probs.argmax().item()
    return GENRES[CLASSES[best]], probs[best].item()
