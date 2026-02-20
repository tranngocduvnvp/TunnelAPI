from fastapi import APIRouter
from app.core.config import settings
from app.schemas.openai import Usage
import time

router = APIRouter()

@router.get("/models")
async def list_models():
    models_data = []
    for model_id in settings.MODEL_MAPPING.keys():
        models_data.append({
            "id": model_id,
            "object": "model",
            "created": int(time.time()),
            "owned_by": "gemini-tunnel"
        })
    
    return {
        "object": "list",
        "data": models_data
    }
