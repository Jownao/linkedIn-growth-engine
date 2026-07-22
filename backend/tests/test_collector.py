import pytest
from backend.app.agents.collector_agent import CollectorAgent, RawFeedItem


@pytest.mark.asyncio
async def test_collector_agent_hash_generation():
    item1 = RawFeedItem(
        title="Polars 1.0 Released: Fast DataFrames for Python",
        url="https://example.com/polars-1-0",
        raw_content="Polars 1.0 has been officially released with new GPU acceleration support."
    )
    item2 = RawFeedItem(
        title="Polars 1.0 Released: Fast DataFrames for Python",
        url="https://example.com/polars-1-0",
        raw_content="Polars 1.0 description variation."
    )
    # Different content text, but same URL + title -> same MD5 hash
    assert item1.content_hash == item2.content_hash


@pytest.mark.asyncio
async def test_collector_agent_fallback_analysis():
    agent = CollectorAgent()
    item = RawFeedItem(
        title="Novo recurso no Apache Spark 3.5",
        url="https://example.com/spark-35",
        raw_content="O Apache Spark 3.5 traz melhorias significativas no componente Spark SQL."
    )
    res = await agent.analyze_item(item)
    assert res is not None
    assert "is_relevant" in res
    assert "summary" in res
