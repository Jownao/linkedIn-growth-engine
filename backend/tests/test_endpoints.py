from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.db.session import get_db

# Mock DB Session fixture for testing without requiring a live Postgres instance
async def mock_get_db():
    session = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_result.scalar_one_or_none.return_value = None
    session.execute.return_value = mock_result
    yield session

app.dependency_overrides[get_db] = mock_get_db
client = TestClient(app)


def test_sources_all_endpoint():
    response = client.get("/sources/all")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_sources_bulk_endpoint():
    payload = {
        "sources": [
            {"name": "Blog Iceberg", "source_type": "rss", "url": "https://iceberg.apache.org/feed.xml"},
            {"name": "DuckDB Feed", "source_type": "rss", "url": "https://duckdb.org/feed.xml"}
        ]
    }
    response = client.post("/sources/bulk", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "created_count" in data
    assert "skipped_count" in data


def test_articles_filter_endpoint():
    response = client.get("/articles/?category=Data+Engineering&search=test")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_logs_endpoint():
    response = client.get("/logs/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_posts_list_endpoint():
    response = client.get("/posts/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
