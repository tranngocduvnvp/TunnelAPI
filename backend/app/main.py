import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import chat, models, keys, stats, session
from app.core.database import engine
from app.models import models as db_models

# Create tables on startup
db_models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="TunnelAPI", version="1.0.0", description="OpenAI-compatible Gemini Gateway")

# Allow origins from env var (comma-separated) for Docker Compose flexibility
_cors_origins_raw = os.getenv("CORS_ORIGINS", "http://localhost:3000")
cors_origins = [o.strip() for o in _cors_origins_raw.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OpenAI-compatible endpoints
app.include_router(chat.router, prefix="/v1", tags=["chat"])
app.include_router(models.router, prefix="/v1", tags=["models"])

# Management endpoints
app.include_router(keys.router, prefix="/v1", tags=["keys"])
app.include_router(stats.router, prefix="/v1", tags=["stats"])
app.include_router(session.router, prefix="/v1", tags=["session"])


@app.get("/")
async def root():
    return {"message": "TunnelAPI is running", "docs": "/docs"}
