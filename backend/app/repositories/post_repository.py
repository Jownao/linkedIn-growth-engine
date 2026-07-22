from datetime import datetime
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.db.models import Post


class PostRepository:
    """Repositório de Acesso aos dados da tabela Posts."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        title: str,
        hook: str,
        body: str,
        call_to_action: Optional[str] = None,
        tags: Optional[List[str]] = None,
        idea_id: Optional[int] = None,
        status: str = "draft"
    ) -> Post:
        post = Post(
            title=title,
            hook=hook,
            body=body,
            call_to_action=call_to_action,
            tags=tags or [],
            idea_id=idea_id,
            status=status
        )
        self.db.add(post)
        await self.db.flush()
        return post

    async def get_by_id(self, post_id: int) -> Optional[Post]:
        result = await self.db.execute(select(Post).where(Post.id == post_id))
        return result.scalar_one_or_none()

    async def get_all(self, status: Optional[str] = None) -> List[Post]:
        query = select(Post).order_by(Post.created_at.desc())
        if status:
            query = query.where(Post.status == status)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def update_status(self, post_id: int, new_status: str) -> Optional[Post]:
        post = await self.get_by_id(post_id)
        if post:
            post.status = new_status
            await self.db.flush()
        return post

    async def update(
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
        post = await self.get_by_id(post_id)
        if not post:
            return None

        if title is not None:
            post.title = title
        if hook is not None:
            post.hook = hook
        if body is not None:
            post.body = body
        if call_to_action is not None:
            post.call_to_action = call_to_action
        if tags is not None:
            post.tags = tags
        if status is not None:
            post.status = status
        if scheduled_for is not None:
            post.scheduled_for = scheduled_for

        await self.db.flush()
        return post

    async def delete(self, post_id: int) -> bool:
        post = await self.get_by_id(post_id)
        if post:
            await self.db.delete(post)
            await self.db.flush()
            return True
        return False
