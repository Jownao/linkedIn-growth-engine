from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.api.schemas import SourceCreate, SourceResponse
from backend.app.db.session import get_db
from backend.app.repositories.source_repository import SourceRepository

router = APIRouter(prefix="/sources", tags=["Sources"])


class SourceBulkCreateRequest(BaseModel):
    sources: List[SourceCreate]


@router.get("/", response_model=List[SourceResponse])
async def list_sources(db: AsyncSession = Depends(get_db)):
    """Retorna fontes ativas."""
    repo = SourceRepository(db)
    return await repo.get_all_active()


@router.get("/all", response_model=List[SourceResponse])
async def list_all_sources(db: AsyncSession = Depends(get_db)):
    """Retorna todas as fontes (ativas e inativas)."""
    repo = SourceRepository(db)
    return await repo.get_all()


@router.post("/", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_source(payload: SourceCreate, db: AsyncSession = Depends(get_db)):
    repo = SourceRepository(db)
    try:
        return await repo.create(name=payload.name, source_type=payload.source_type, url=payload.url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro ao criar fonte: {str(e)}")


@router.post("/bulk", status_code=status.HTTP_201_CREATED)
async def create_sources_bulk(payload: SourceBulkCreateRequest, db: AsyncSession = Depends(get_db)):
    """Cadastro em massa de múltiplas fontes de uma só vez."""
    repo = SourceRepository(db)
    try:
        items = [s.model_dump() for s in payload.sources]
        return await repo.create_bulk(items)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erro no cadastro em massa: {str(e)}")


@router.patch("/{source_id}/toggle", response_model=SourceResponse)
async def toggle_source_active(source_id: int, db: AsyncSession = Depends(get_db)):
    repo = SourceRepository(db)
    updated = await repo.toggle_active(source_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Fonte não encontrada")
    return updated


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(source_id: int, db: AsyncSession = Depends(get_db)):
    repo = SourceRepository(db)
    success = await repo.delete(source_id)
    if not success:
        raise HTTPException(status_code=404, detail="Fonte não encontrada")
    return None
