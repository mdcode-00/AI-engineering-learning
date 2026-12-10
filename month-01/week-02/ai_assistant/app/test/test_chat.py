from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "message": "AI Assistant API is running"
    }

@patch(
    "app.routes.chat.generate_response",
    new_callable=AsyncMock
)
def test_chat_success(mock_ai):

    mock_ai.return_value ={ "response": "Hello, how can I assist you today?",
    "input_tokens": 5,
    "output_tokens": 8,
    }

    response = client.post(
        "/chat/",
        json={"message": "Hello"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["response"] == "Hello, how can I assist you today?"
    assert data["input_tokens"] == 5
    assert data["output_tokens"] == 8
    assert "request_id" in data

def test_empty_message():
    response = client.post(
        "/chat/",
        json={{
            "message": ""
        }}
    )
    assert response.status_code == 422

def test_missing_message():
    response = client.post(
        "/chat/",
        json={}
    )
    assert response.status_code == 422

@patch(
    "app.routes.chat.generate_response",
    new_callable=AsyncMock
)
def test_ai_service_error(mock_ai):
    mock_ai.side_effect  = RuntimeError("AI service is unavailable")
    response = client.post(
        "/chat/",
        json={"message": "Hello"}
    )

    assert response.status_code == 500