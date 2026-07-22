from datetime import datetime
from typing import Any, Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.agents.reviewer_agent import ReviewerAgent
from backend.app.agents.writer_agent import WriterAgent
from backend.app.core.logging import logger
from backend.app.db.models import Post
from backend.app.repositories.post_repository import PostRepository


class PostService:
    """Serviço de Negócio que orquestra a geração e revisão de posts com IA."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.post_repo = PostRepository(db)
        self.writer = WriterAgent()
        self.reviewer = ReviewerAgent()

    async def generate_post_from_topic(
        self,
        title: str,
        summary: str,
        angle: str = "Técnico Prático",
        run_review: bool = True
    ) -> Post:
        """Pipeline Completo: Writer Agent -> Reviewer Agent -> Postgres DB."""
        logger.info("Generating post draft", title=title, angle=angle)

        # 1. Geração pelo Writer Agent
        draft = await self.writer.write_post(title=title, summary=summary, angle=angle)

        hook = draft.get("hook", title)
        body = draft.get("body", summary)
        cta = draft.get("call_to_action", "")
        tags = draft.get("tags", ["#EngenhariaDeDados", "#Python"])

        # 2. Polimento pelo Reviewer Agent (opcional)
        if run_review:
            try:
                reviewed = await self.reviewer.review_post(hook=hook, body=body, call_to_action=cta)
                hook = reviewed.get("hook", hook)
                body = reviewed.get("body", body)
                cta = reviewed.get("call_to_action", cta)
                tags = reviewed.get("tags", tags)
            except Exception as e:
                logger.warning("Reviewer Agent error, keeping original draft", error=str(e))

        # 3. Persistência no banco
        post = await self.post_repo.create(
            title=title,
            hook=hook,
            body=body,
            call_to_action=cta,
            tags=tags,
            status="draft"
        )

        logger.info("Post draft successfully created and saved", post_id=post.id)
        return post

    async def list_posts(self, status: Optional[str] = None) -> List[Post]:
        return await self.post_repo.get_all(status=status)

    async def update_post_status(self, post_id: int, new_status: str) -> Optional[Post]:
        return await self.post_repo.update_status(post_id=post_id, new_status=new_status)

    async def update_post(
        self,
        post_id: int,
        title: Optional[str] = None,
        hook: Optional[str] = None,
        body: Optional[str] = None,
        call_to_action: Optional[str] = None,
        tags: Optional[List[str]] = None,
        status: Optional[str] = None,
        scheduled_for: Optional[datetime] = None
    ) -> Optional[Post]:
        return await self.post_repo.update(
            post_id=post_id,
            title=title,
            hook=hook,
            body=body,
            call_to_action=call_to_action,
            tags=tags,
            status=status,
            scheduled_for=scheduled_for
        )

    async def delete_post(self, post_id: int) -> bool:
        return await self.post_repo.delete(post_id=post_id)
