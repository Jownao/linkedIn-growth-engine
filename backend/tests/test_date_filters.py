from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.db.session import get_db

async def mock_get_db():
    session = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    session.execute.return_value = mock_result
    yield session

app.dependency_overrides[get_db] = mock_get_db
client = TestClient(app)


def test_articles_list_date_filters():
    response = client.get("/articles/?days=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

    response_custom = client.get("/articles/?start_date=2026-07-01&end_date=2026-07-31")
    assert response_custom.status_code == 200
    assert isinstance(response_custom.json(), list)


def test_articles_recommend_date_filters():
    response = client.post("/articles/recommend?days=3")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
