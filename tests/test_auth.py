from fastapi.testclient import TestClient
from app.main import app
from app.core.database import get_db, Base, engine
from app.models import models
from unittest.mock import AsyncMock, patch
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup test DB
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine_test = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

Base.metadata.create_all(bind=engine_test)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="module")
def db_session():
    # Create tables
    Base.metadata.create_all(bind=engine_test)
    db = TestingSessionLocal()
    yield db
    db.close()
    # Drop tables
    Base.metadata.drop_all(bind=engine_test)

def test_auth_flow(db_session):
    # 1. Create API Key
    key_str = "sk-test-123"
    api_key = models.ApiKey(key=key_str)
    db_session.add(api_key)
    db_session.commit()
    
    # 2. Test without key
    response = client.post("/v1/chat/completions", json={
        "model": "gemini-3-pro",
        "messages": [{"role": "user", "content": "Hi"}]
    })
    assert response.status_code == 401
    
    # 3. Test with invalid key
    response = client.post("/v1/chat/completions", json={
        "model": "gemini-3-pro",
        "messages": [{"role": "user", "content": "Hi"}]
    }, headers={"Authorization": "Bearer invalid-key"})
    assert response.status_code == 401

    # 4. Test with valid key (mock browser)
    with patch("app.api.endpoints.chat.browser_manager.send_message", new_callable=AsyncMock) as mock_send:
        mock_send.return_value = "Hello"
        
        response = client.post("/v1/chat/completions", json={
            "model": "gemini-3-pro",
            "messages": [{"role": "user", "content": "Hi"}]
        }, headers={"Authorization": f"Bearer {key_str}"})
        
        assert response.status_code == 200
        assert response.json()["choices"][0]["message"]["content"] == "Hello"
        
        # Verify usage logged
        log = db_session.query(models.RequestLog).first()
        assert log is not None
        assert log.api_key_id == api_key.id
