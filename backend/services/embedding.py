import io

import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

_MODEL_NAME = "openai/clip-vit-base-patch32"
_model = CLIPModel.from_pretrained(_MODEL_NAME)
_processor = CLIPProcessor.from_pretrained(_MODEL_NAME)
_model.eval()


def get_image_embedding(image_bytes: bytes) -> list[float]:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    inputs = _processor(images=image, return_tensors="pt")

    with torch.no_grad():
        output = _model.get_image_features(**inputs)

    features = output.pooler_output if hasattr(output, "pooler_output") else output
    normalized = features / features.norm(p=2, dim=-1, keepdim=True)
    return normalized.squeeze(0).tolist()
