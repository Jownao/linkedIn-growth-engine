import hashlib
import feedparser
from typing import Any, Dict, List, Optional
from backend.app.agents.base_agent import BaseAgent
from backend.app.core.logging import logger


class RawFeedItem:
    """Representação interna de um item bruto coletado de um RSS/API."""

    def __init__(self, title: str, url: str, raw_content: str, author: Optional[str] = None, published_at: Optional[str] = None):
        self.title = title.strip()
        self.url = url.strip()
        self.raw_content = raw_content.strip()
        self.author = author
        self.published_at = published_at
        self.content_hash = self._generate_hash()

    def _generate_hash(self) -> str:
        """Gera Hash MD5 único combinando URL canônica e título para desduplicação O(1)."""
        normalized_str = f"{self.url.lower()}|{self.title.lower()}"
        return hashlib.md5(normalized_str.encode("utf-8")).hexdigest()


class CollectorAgent(BaseAgent):
    """Agente responsável por buscar matérias brutas e usar IA para filtrar relevância e resumir."""

    def __init__(self):
        super().__init__(prompt_filename="collector.yaml")

    def fetch_rss_feed(self, rss_url: str) -> List[RawFeedItem]:
        """Lê um Feed RSS/Atom usando feedparser e extrai os itens brutos."""
        logger.info("Fetching RSS feed", url=rss_url)
        feed = feedparser.parse(rss_url)
        items = []

        for entry in feed.entries[:5]:  # Limita aos 5 mais recentes por feed para respeitar cota de IA
            title = entry.get("title", "")
            link = entry.get("link", "")
            summary = entry.get("summary", entry.get("description", ""))
            author = entry.get("author", None)
            published = entry.get("published", None)

            if title and link:
                items.append(RawFeedItem(
                    title=title,
                    url=link,
                    raw_content=summary,
                    author=author,
                    published_at=published
                ))

        logger.info("RSS feed fetched successfully", items_found=len(items), url=rss_url)
        return items

    async def analyze_item(self, item: RawFeedItem) -> Dict[str, Any]:
        """Usa Gemini API para determinar se o item é relevante e gerar um resumo."""
        import asyncio
        await asyncio.sleep(0.5)  # Pequeno delay para respeitar o rate-limit (RPM) da Gemini Free Tier
        prompt_vars = {
            "title": item.title,
            "url": item.url,
            "raw_content": item.raw_content[:2000]  # Limita tamanho para economizar tokens
        }
        return await self.generate_response(user_prompt_vars=prompt_vars, json_output=True)
