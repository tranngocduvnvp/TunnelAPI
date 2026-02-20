from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import models

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_api_key(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    # For simplicity, we use the token directly as the API Key string
    api_key = db.query(models.ApiKey).filter(models.ApiKey.key == token).first()
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not api_key.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API Key is inactive",
        )
    return api_key
