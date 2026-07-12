import io

import cv2
import numpy as np
from fastapi import HTTPException
from PIL import Image
from rembg import remove


def is_image_blurry(image_bytes: bytes, threshold: float = 100.0) -> bool:
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_GRAYSCALE)
    variance = cv2.Laplacian(image, cv2.CV_64F).var()
    return variance < threshold


def process_clothing_image(input_bytes: bytes) -> bytes:
    if is_image_blurry(input_bytes):
        raise HTTPException(status_code=400, detail="L'image est trop floue. Veuillez réessayer.")

    cutout_bytes = remove(input_bytes)
    cutout = Image.open(io.BytesIO(cutout_bytes)).convert("RGBA")

    alpha = np.array(cutout.getchannel("A"))
    transparent_ratio = np.mean(alpha < 10)
    if transparent_ratio > 0.95:
        raise HTTPException(status_code=400, detail="Aucun vêtement détecté sur la photo.")

    background = Image.new("RGBA", cutout.size, (255, 255, 255, 255))
    background.alpha_composite(cutout)
    result = background.convert("RGB")

    output = io.BytesIO()
    result.save(output, format="WEBP")
    return output.getvalue()
