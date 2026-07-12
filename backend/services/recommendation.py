import random

from services.supabase_client import supabase


def generate_look(user_id: str) -> dict:
    reference_looks = supabase.table("reference_looks").select("*").execute().data
    reference_look = random.choice(reference_looks)
    style_vector = reference_look["style_vector"]

    top_matches = supabase.rpc(
        "match_outfit",
        {
            "query_embedding": style_vector,
            "target_user_id": user_id,
            "target_category": "Hauts",
            "match_count": 1,
        },
    ).execute().data

    bottom_matches = supabase.rpc(
        "match_outfit",
        {
            "query_embedding": style_vector,
            "target_user_id": user_id,
            "target_category": "Bas",
            "match_count": 1,
        },
    ).execute().data

    return {
        "reference_look": reference_look["description"],
        "items": [*top_matches, *bottom_matches],
    }
