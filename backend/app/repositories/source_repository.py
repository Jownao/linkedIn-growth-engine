from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.db.models import Source


class SourceRepository:
    """Repositório de Acesso aos dados da tabela Sources."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, name: str, source_type: str, url: str) -> Source:
        source = Source(name=name, source_type=source_type, url=url)
        self.db.add(source)
        await self.db.flush()
        return source

    async def create_bulk(self, items: List[dict]) -> dict:
        created_count = 0
        skipped_count = 0
        created_sources = []

        for item in items:
            url = item.get("url")
            name = item.get("name") or url
            source_type = item.get("source_type") or "rss"

            if not url:
                continue

            existing = await self.db.execute(select(Source).where(Source.url == url))
            if existing.scalar_one_or_none():
                skipped_count += 1
                continue

            source = Source(name=name, source_type=source_type, url=url)
            self.db.add(source)
            created_sources.append(source)
            created_count += 1

        if created_count > 0:
            await self.db.flush()

        return {
            "created_count": created_count,
            "skipped_count": skipped_count,
            "created_sources": [
                {
                    "id": s.id,
                    "name": s.name,
                    "source_type": s.source_type,
                    "url": s.url,
                    "is_active": s.is_active
                }
                for s in created_sources
            ]
        }

    async def get_by_id(self, source_id: int) -> Optional[Source]:
        result = await self.db.execute(select(Source).where(Source.id == source_id))
        return result.scalar_one_or_none()

    async def get_all_active(self) -> List[Source]:
        result = await self.db.execute(select(Source).where(Source.is_active.is_(True)))
        return list(result.scalars().all())

    async def get_all(self) -> List[Source]:
        result = await self.db.execute(select(Source).order_by(Source.created_at.desc()))
        return list(result.scalars().all())

    async def toggle_active(self, source_id: int) -> Optional[Source]:
        source = await self.get_by_id(source_id)
        if source:
            source.is_active = not source.is_active
            await self.db.flush()
        return source

    async def delete(self, source_id: int) -> bool:
        source = await self.get_by_id(source_id)
        if source:
            await self.db.delete(source)
            await self.db.flush()
            return True
        return False
