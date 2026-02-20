from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import AsyncMock, patch
import pytest

client = TestClient(app)

@pytest.mark.asyncio
async def test_chat_completions():
    # Mock browser_manager.send_message
    with patch("app.api.endpoints.chat.browser_manager.send_message", new_callable=AsyncMock) as mock_send:
        mock_send.return_value = "Hello from Gemini"
        
        response = client.post("/v1/chat/completions", json={
            "model": "gemini-3-pro",
            "messages": [{"role": "user", "content": "Hi"}]
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["object"] == "chat.completion"
        assert len(data["choices"]) == 1
        assert data["choices"][0]["message"]["content"] == "Hello from Gemini"
        
        mock_send.assert_called_once()
