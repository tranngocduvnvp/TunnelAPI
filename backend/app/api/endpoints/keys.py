from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import models
from pydantic import BaseModel
import secrets
import datetime

router = APIRouter()


class ApiKeyOut(BaseModel):
    id: int
    key: str
    is_active: bool
    created_at: datetime.datetime
    rate_limit: int
    request_count: int = 0

    class Config:
        from_attributes = True


class ApiKeyPatch(BaseModel):
    is_active: bool


@router.post("/keys", response_model=ApiKeyOut)
def create_api_key(db: Session = Depends(get_db)):
    key_str = f"sk-tunnel-{secrets.token_urlsafe(16)}"
    db_key = models.ApiKey(key=key_str)
    db.add(db_key)
    db.commit()
    db.refresh(db_key)
    count = db.query(models.RequestLog).filter(models.RequestLog.api_key_id == db_key.id).count()
    return ApiKeyOut(
        id=db_key.id, key=db_key.key, is_active=db_key.is_active,
        created_at=db_key.created_at, rate_limit=db_key.rate_limit, request_count=count
    )


@router.get("/keys", response_model=list[ApiKeyOut])
def list_api_keys(db: Session = Depends(get_db)):
    keys = db.query(models.ApiKey).order_by(models.ApiKey.created_at.desc()).all()
    result = []
    for k in keys:
        count = db.query(models.RequestLog).filter(models.RequestLog.api_key_id == k.id).count()
        result.append(ApiKeyOut(
            id=k.id, key=k.key, is_active=k.is_active,
            created_at=k.created_at, rate_limit=k.rate_limit, request_count=count
        ))
    return result


@router.patch("/keys/{key_id}", response_model=ApiKeyOut)
def toggle_api_key(key_id: int, patch: ApiKeyPatch, db: Session = Depends(get_db)):
    db_key = db.query(models.ApiKey).filter(models.ApiKey.id == key_id).first()
    if not db_key:
        raise HTTPException(status_code=404, detail="Key not found")
    db_key.is_active = patch.is_active
    db.commit()
    db.refresh(db_key)
    count = db.query(models.RequestLog).filter(models.RequestLog.api_key_id == db_key.id).count()
    return ApiKeyOut(
        id=db_key.id, key=db_key.key, is_active=db_key.is_active,
        created_at=db_key.created_at, rate_limit=db_key.rate_limit, request_count=count
    )


@router.delete("/keys/{key_id}")
def delete_api_key(key_id: int, db: Session = Depends(get_db)):
    db_key = db.query(models.ApiKey).filter(models.ApiKey.id == key_id).first()
    if not db_key:
        raise HTTPException(status_code=404, detail="Key not found")
    db.delete(db_key)
    db.commit()
    return {"detail": "Key deleted"}
