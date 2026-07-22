from sqlalchemy import text
from backend.app.core.logging import logger
from backend.app.db.base import Base
from backend.app.db.session import engine
import backend.app.db.models  # Register models


from sqlalchemy import text, select
from backend.app.core.logging import logger
from backend.app.db.base import Base
from backend.app.db.session import engine, AsyncSessionLocal
from backend.app.db.models import Source
import backend.app.db.models  # Register models

DEFAULT_SOURCES = [
    {"name": "Hacker News RSS", "source_type": "rss", "url": "https://news.ycombinator.com/rss"},
    {"name": "Dev.to Data Engineering", "source_type": "rss", "url": "https://dev.to/feed/tag/dataengineering"},
    {"name": "AWS Big Data Blog", "source_type": "rss", "url": "https://aws.amazon.com/blogs/big-data/feed/"},
]


async def init_db():
    """Inicializa as extensões do PostgreSQL (pgvector), cria as tabelas e popula fontes padrão."""
    async with engine.begin() as conn:
        logger.info("Verificando/Criando extensão pgvector no PostgreSQL...")
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))

        logger.info("Criando tabelas do banco de dados se não existirem...")
        await conn.run_sync(Base.metadata.create_all)

    # Popula fontes de dados padrão se o banco estiver vazio
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Source))
        existing_sources = result.scalars().all()
        if not existing_sources:
            logger.info("Populando fontes de dados RSS padrão em Engenharia de Dados...")
            for src in DEFAULT_SOURCES:
                session.add(Source(name=src["name"], source_type=src["source_type"], url=src["url"]))
            await session.commit()
            logger.info("Fontes padrão populadas com sucesso!")

    logger.info("Banco de Dados inicializado com sucesso!")


if __name__ == "__main__":
    import asyncio
    asyncio.run(init_db())
