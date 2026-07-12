import sys
import uuid
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from services.embedding import get_image_embedding  # noqa: E402
from services.supabase_client import supabase  # noqa: E402

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "curated_looks"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
BATCH_SIZE = 50


def build_description(file_path: Path) -> str:
    return file_path.stem.replace("_", " ").replace("-", " ")


def build_rows() -> list[dict]:
    rows = []
    for file_path in sorted(DATA_DIR.iterdir()):
        if file_path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue

        image_bytes = file_path.read_bytes()
        embedding = get_image_embedding(image_bytes)

        rows.append(
            {
                "id": str(uuid.uuid4()),
                "description": build_description(file_path),
                "style_vector": embedding,
            }
        )
    return rows


def insert_in_batches(rows: list[dict], batch_size: int = BATCH_SIZE) -> None:
    for i in range(0, len(rows), batch_size):
        batch = rows[i : i + batch_size]
        supabase.table("reference_looks").insert(batch).execute()
        print(f"Inserted batch {i // batch_size + 1} ({len(batch)} rows)")


def main() -> None:
    rows = build_rows()
    insert_in_batches(rows)


if __name__ == "__main__":
    main()
