from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.api.schemas import ExecutionLogResponse
from backend.app.db.models import ExecutionLog
from backend.app.db.session import get_db

router = APIRouter(prefix="/logs", tags=["Execution Logs & Telemetry"])


@router.get("/", response_model=List[ExecutionLogResponse])
async def list_logs(
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db)
):
    """Retorna os últimos logs de execução dos Agentes de IA."""
    query = select(ExecutionLog).order_by(ExecutionLog.created_at.desc()).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())
