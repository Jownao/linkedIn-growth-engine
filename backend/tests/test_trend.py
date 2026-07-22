import pytest
from fastapi.testclient import TestClient
from backend.app.agents.trend_agent import TrendAgent
from backend.app.main import app
from backend.app.db.session import get_db
from unittest.mock import AsyncMock, MagicMock

# Mock DB Session fixture
async def mock_get_db():
    session = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    session.execute.return_value = mock_result
    yield session

app.dependency_overrides[get_db] = mock_get_db
client = TestClient(app)


@pytest.mark.asyncio
async def test_trend_agent_recommendations():
    agent = TrendAgent()
    sample_articles = [
        {"id": 1, "title": "Apache Iceberg vs Delta Lake", "category": "Data Engineering", "summary": "Comparativo técnico"},
        {"id": 2, "title": "Polars 1.0 Release", "category": "Python", "summary": "Lançamento do Polars 1.0"}
    ]
    recs = await agent.recommend_articles(sample_articles)
    assert recs is not None
    assert len(recs) > 0
    assert "score" in recs[0]
    assert "reasoning" in recs[0]


def test_recommend_endpoint():
    response = client.post("/articles/recommend")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
