import pytest
from backend.app.agents.writer_agent import WriterAgent


@pytest.mark.asyncio
async def test_writer_agent_generation():
    writer = WriterAgent()
    res = await writer.write_post(
        title="Apache Iceberg vs Delta Lake",
        summary="Comparativo entre formatos de tabela open source para Data Lakes modernos."
    )
    assert res is not None
    assert "hook" in res
    assert "body" in res
    assert "tags" in res
    assert len(res["tags"]) > 0
