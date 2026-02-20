from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.models import models
from pydantic import BaseModel
from typing import Optional
import datetime

router = APIRouter()


class StatsResponse(BaseModel):
    total_requests: int
    total_tokens: int
    total_cost: float
    today_requests: int
    today_tokens: int
    today_cost: float


class LogEntry(BaseModel):
    id: int
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float
    created_at: datetime.datetime
    api_key: Optional[str] = None


class LogsResponse(BaseModel):
    items: list[LogEntry]
    total: int
    page: int
    page_size: int


@router.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)):
    today = datetime.date.today()
    today_start = datetime.datetime.combine(today, datetime.time.min)

    # All-time
    all_time = db.query(
        func.count(models.RequestLog.id),
        func.coalesce(func.sum(models.RequestLog.total_tokens), 0),
        func.coalesce(func.sum(models.RequestLog.cost), 0.0),
    ).one()

    # Today
    today_q = db.query(
        func.count(models.RequestLog.id),
        func.coalesce(func.sum(models.RequestLog.total_tokens), 0),
        func.coalesce(func.sum(models.RequestLog.cost), 0.0),
    ).filter(models.RequestLog.created_at >= today_start).one()

    return StatsResponse(
        total_requests=all_time[0],
        total_tokens=all_time[1],
        total_cost=round(float(all_time[2]), 6),
        today_requests=today_q[0],
        today_tokens=today_q[1],
        today_cost=round(float(today_q[2]), 6),
    )


@router.get("/logs", response_model=LogsResponse)
def get_logs(
    page: int = 1,
    page_size: int = 20,
    model: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.RequestLog)
    if model:
        query = query.filter(models.RequestLog.model == model)

    total = query.count()
    logs = (
        query.order_by(models.RequestLog.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    items = []
    for log in logs:
        items.append(LogEntry(
            id=log.id,
            model=log.model,
            prompt_tokens=log.prompt_tokens,
            completion_tokens=log.completion_tokens,
            total_tokens=log.total_tokens,
            cost=round(float(log.cost), 6),
            created_at=log.created_at,
            api_key=log.api_key.key[:20] + "..." if log.api_key else None,
        ))

    return LogsResponse(items=items, total=total, page=page, page_size=page_size)
