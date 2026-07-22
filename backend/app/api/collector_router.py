from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.db.session import get_db
from backend.app.services.collector_service import CollectorService

router = APIRouter(prefix="/collector", tags=["Collector Agent"])


@router.post("/run-all", response_model=List[Dict[str, Any]])
async def run_all_collectors(db: AsyncSession = Depends(get_db)):
    """Dispara o pipeline do Collector Agent para todas as fontes ativas."""
    service = CollectorService(db)
    return await service.run_all_sources()


@router.post("/run/{source_id}", response_model=Dict[str, Any])
async def run_collector_for_source(source_id: int, db: AsyncSession = Depends(get_db)):
    """Dispara a coleta para uma fonte específica por ID."""
    service = CollectorService(db)
    result = await service.run_collection_for_source(source_id)
    if result.get("status") == "error":
        raise HTTPException(status_code=404, detail=result.get("message"))
    return result
