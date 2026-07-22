from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pgvector.sqlalchemy import Vector
from backend.app.db.models import Article, ArticleEmbedding


class ArticleRepository:
    """Repositório de Acesso aos dados da tabela Articles e embeddings com pgvector."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_content_hash(self, content_hash: str) -> Optional[Article]:
        """Camada 1 de Desduplicação: Busca por Hash MD5 de URL/Título O(1)."""
        result = await self.db.execute(select(Article).where(Article.content_hash == content_hash))
        return result.scalar_one_or_none()

    async def find_similar_articles(self, embedding_vector: List[float], distance_threshold: float = 0.15) -> List[Article]:
        """Camada 2 de Desduplicação: Busca Semântica via Cosine Distance no pgvector."""
        query = (
            select(Article)
            .join(ArticleEmbedding)
            .where(ArticleEmbedding.embedding.cosine_distance(embedding_vector) < distance_threshold)
            .limit(5)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def create_article_with_embedding(
        self,
        source_id: int,
        title: str,
        url: str,
        content_hash: str,
        summary: Optional[str] = None,
        embedding_vector: Optional[List[float]] = None
    ) -> Article:
        article = Article(
            source_id=source_id,
            title=title,
            url=url,
            content_hash=content_hash,
            summary=summary
        )
        self.db.add(article)
        await self.db.flush()

        if embedding_vector:
            art_embedding = ArticleEmbedding(
                article_id=article.id,
                embedding=embedding_vector
            )
            self.db.add(art_embedding)
            await self.db.flush()

        return article
