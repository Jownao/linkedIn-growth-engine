import asyncio
from typing import Any, Dict, List
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.agents.collector_agent import CollectorAgent, RawFeedItem
from backend.app.core.logging import logger
from backend.app.repositories.article_repository import ArticleRepository
from backend.app.repositories.source_repository import SourceRepository


class CollectorService:
    """Serviço de Negócio que orquestra a Coleta, Desduplicação em 2 Camadas e Armazenamento."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.source_repo = SourceRepository(db)
        self.article_repo = ArticleRepository(db)
        self.agent = CollectorAgent()

    async def run_collection_for_source(self, source_id: int) -> Dict[str, Any]:
        """Executa o pipeline de coleta para uma fonte específica."""
        source = await self.source_repo.get_by_id(source_id)
        if not source or not source.is_active:
            logger.warning("Source not found or inactive", source_id=source_id)
            return {"status": "error", "message": "Fonte não encontrada ou inativa", "processed": 0}

        raw_items: List[RawFeedItem] = []
        if source.source_type == "rss":
            # Executa a busca síncrona do RSS em uma thread para não bloquear o event loop
            raw_items = await asyncio.to_thread(self.agent.fetch_rss_feed, source.url)
        else:
            logger.info("Unsupported source type for automated fetch", source_type=source.source_type)
            return {"status": "skipped", "message": f"Tipo de fonte {source.source_type} não suportado ainda", "processed": 0}

        saved_count = 0
        skipped_duplicates = 0
        rejected_irrelevant = 0

        for item in raw_items:
            # Camada 1 de Desduplicação: Hash MD5 de URL/Título (O(1))
            existing = await self.article_repo.get_by_content_hash(item.content_hash)
            if existing:
                skipped_duplicates += 1
                continue

            # Avaliação pelo CollectorAgent (Gemini API)
            evaluation = await self.agent.analyze_item(item)
            if not evaluation.get("is_relevant", False):
                rejected_irrelevant += 1
                continue

            # Salva no Banco PostgreSQL
            await self.article_repo.create_article_with_embedding(
                source_id=source.id,
                title=item.title,
                url=item.url,
                content_hash=item.content_hash,
                summary=evaluation.get("summary"),
                embedding_vector=None
            )
            saved_count += 1

        logger.info(
            "Collection cycle completed",
            source_name=source.name,
            saved=saved_count,
            duplicates_skipped=skipped_duplicates,
            irrelevant_rejected=rejected_irrelevant
        )

        return {
            "status": "success",
            "source_name": source.name,
            "saved_articles": saved_count,
            "duplicates_skipped": skipped_duplicates,
            "irrelevant_rejected": rejected_irrelevant
        }

    async def run_all_sources(self) -> List[Dict[str, Any]]:
        """Executa a coleta para todas as fontes ativas cadastradas em lote."""
        active_sources = await self.source_repo.get_all_active()
        results = []
        
        # Executa as fontes sequencialmente para a sessão AsyncSession do SQLAlchemy,
        # mas utilizando asyncio.to_thread para requisições de RSS de alta velocidade.
        for source in active_sources:
            try:
                res = await self.run_collection_for_source(source.id)
                results.append(res)
            except Exception as e:
                logger.error("Error collecting source", source_id=source.id, error=str(e))
                results.append({"status": "error", "source_id": source.id, "message": str(e)})

        return results
