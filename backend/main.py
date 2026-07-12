import os

from fastapi import Depends, FastAPI, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from services.auth import get_authenticated_user_id
from services.embedding import get_image_embedding
from services.image_processor import process_clothing_image
from services.recommendation import generate_look
from services.supabase_client import supabase

app = FastAPI()

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/ping")
def ping() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/process-image")
async def process_image(file: UploadFile) -> Response:
    input_bytes = await file.read()
    output_bytes = process_clothing_image(input_bytes)
    return Response(content=output_bytes, media_type="image/webp")


@app.post("/api/clothing-items")
async def create_clothing_item(
    file: UploadFile,
    image_url: str = Form(...),
    category: str = Form(...),
    user_id: str = Depends(get_authenticated_user_id),
) -> dict[str, str]:
    image_bytes = await file.read()
    embedding = get_image_embedding(image_bytes)

    supabase.table("clothing_items").insert(
        {
            "user_id": user_id,
            "image_url": image_url,
            "category": category,
            "embedding": embedding,
        }
    ).execute()

    return {"status": "ok"}


@app.get("/api/recommend-look")
def recommend_look(user_id: str = Depends(get_authenticated_user_id)) -> dict:
    return generate_look(user_id)


@app.delete("/api/clothing-items/{item_id}")
def delete_clothing_item(
    item_id: str, user_id: str = Depends(get_authenticated_user_id)
) -> dict[str, str]:
    item = (
        supabase.table("clothing_items")
        .select("image_url")
        .eq("id", item_id)
        .eq("user_id", user_id)
        .single()
        .execute()
        .data
    )
    if not item:
        raise HTTPException(status_code=404, detail="Vêtement introuvable.")

    file_path = item["image_url"].split("/clothing/")[-1]
    supabase.storage.from_("clothing").remove([file_path])

    supabase.table("clothing_items").delete().eq("id", item_id).execute()

    return {"status": "ok"}
