from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.api.schemas import PostResponse, PostUpdate
from backend.app.db.session import get_db
from backend.app.services.post_service import PostService

router = APIRouter(prefix="/posts", tags=["Posts & Writer Agent"])


class GeneratePostRequest(BaseModel):
    title: str
    summary: str
    angle: Optional[str] = "Técnico Prático"


class UpdateStatusRequest(BaseModel):
    status: str  # draft, scheduled, published


@router.get("/", response_model=List[PostResponse])
async def list_posts(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db)
):
    service = PostService(db)
    return await service.list_posts(status=status_filter)


@router.post("/generate", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def generate_post(payload: GeneratePostRequest, db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    try:
        return await service.generate_post_from_topic(
            title=payload.title,
            summary=payload.summary,
            angle=payload.angle or "Técnico Prático"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao gerar post: {str(e)}")


@router.patch("/{post_id}/status", response_model=PostResponse)
async def update_post_status(post_id: int, payload: UpdateStatusRequest, db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    updated = await service.update_post_status(post_id, payload.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Post não encontrado")
    return updated


@router.put("/{post_id}", response_model=PostResponse)
async def update_post(post_id: int, payload: PostUpdate, db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    updated = await service.update_post(
        post_id=post_id,
        title=payload.title,
        hook=payload.hook,
        body=payload.body,
        call_to_action=payload.call_to_action,
        tags=payload.tags,
        status=payload.status,
        scheduled_for=payload.scheduled_for
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Post não encontrado")
    return updated


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(post_id: int, db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    success = await service.delete_post(post_id)
    if not success:
        raise HTTPException(status_code=404, detail="Post não encontrado")
    return None
