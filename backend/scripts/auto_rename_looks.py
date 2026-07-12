import re
import sys
from pathlib import Path

import torch
from PIL import Image
from transformers import BlipForConditionalGeneration, BlipProcessor

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "curated_looks"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MODEL_NAME = "Salesforce/blip-image-captioning-base"


def slugify(caption: str) -> str:
    # minuscules, caractères spéciaux supprimés, espaces -> underscores
    lowered = caption.lower()
    cleaned = re.sub(r"[^a-z0-9\s_]", "", lowered)
    return re.sub(r"\s+", "_", cleaned).strip("_")


def get_unique_path(directory: Path, stem: str, suffix: str) -> Path:
    candidate = directory / f"{stem}{suffix}"
    counter = 1
    while candidate.exists():
        candidate = directory / f"{stem}_{counter}{suffix}"
        counter += 1
    return candidate


def main() -> None:
    if not DATA_DIR.exists():
        print(f"Dossier introuvable : {DATA_DIR}")
        sys.exit(1)

    image_paths = [
        path for path in sorted(DATA_DIR.iterdir()) if path.suffix.lower() in IMAGE_EXTENSIONS
    ]
    if not image_paths:
        print(f"Aucune image trouvée dans : {DATA_DIR}")
        sys.exit(1)

    processor: BlipProcessor = BlipProcessor.from_pretrained(MODEL_NAME)
    model: BlipForConditionalGeneration = BlipForConditionalGeneration.from_pretrained(MODEL_NAME)
    model.eval()

    for index, image_path in enumerate(image_paths, start=1):
        image = Image.open(image_path).convert("RGB")
        inputs = processor(images=image, return_tensors="pt")

        with torch.no_grad():
            output_ids = model.generate(**inputs)

        caption: str = processor.decode(output_ids[0], skip_special_tokens=True)
        new_stem = slugify(caption)
        new_path = get_unique_path(DATA_DIR, new_stem, image_path.suffix.lower())

        image_path.rename(new_path)
        print(f"[{index}/{len(image_paths)}] {image_path.name} -> {new_path.name}")


if __name__ == "__main__":
    main()
