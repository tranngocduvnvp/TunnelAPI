from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session
from app.schemas.openai import ChatCompletionRequest, ChatCompletionResponse, Choice, Message, Usage
from app.services.browser import browser_manager
from app.core.database import get_db
from app.models import models
from app.core.utils import calculate_cost
import time
import uuid

router = APIRouter()

from app.api.deps import get_api_key

@router.post("/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(
    request: ChatCompletionRequest, 
    background_tasks: BackgroundTasks, 
    db: Session = Depends(get_db),
    api_key: models.ApiKey = Depends(get_api_key)
):
    # TODO: Handle streaming
    if request.stream:
        raise HTTPException(status_code=400, detail="Streaming not yet supported")
    
    last_user_message = next((m.content for m in reversed(request.messages) if m.role == "user"), None)
    
    if not last_user_message:
        raise HTTPException(status_code=400, detail="No user message found")
        
    try:
        response_text = await browser_manager.send_message(last_user_message, model=request.model)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    # Calculate usage
    prompt_tokens = len(last_user_message)
    completion_tokens = len(response_text)
    total_tokens = prompt_tokens + completion_tokens
    cost = calculate_cost(request.model, prompt_tokens, completion_tokens)
    
    # Log to DB
    # We use background task to avoid blocking response? 
    # Or just do it here since it's fast with SQLite.
    # Let's do it here to assume consistency for now.
    log_entry = models.RequestLog(
        model=request.model,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=total_tokens,
        cost=cost,
        api_key_id=api_key.id
    )
    db.add(log_entry)
    db.commit()

    return ChatCompletionResponse(
        id=f"chatcmpl-{uuid.uuid4()}",
        model=request.model,
        choices=[
            Choice(
                index=0,
                message=Message(role="assistant", content=response_text),
                finish_reason="stop"
            )
        ],
        usage=Usage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens
        )
    )
