from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.agents.trend_agent import TrendAgent
from backend.app.api.schemas import ArticleResponse
from backend.app.db.models import Article
from backend.app.db.session import get_db

router = APIRouter(prefix="/articles", tags=["Articles"])


def _apply_date_filter(
    query,
    days: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Aplica filtros por número de dias passados ou intervalo de datas YYYY-MM-DD."""
    if days is not None and days > 0:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        query = query.where(Article.created_at >= cutoff)
    else:
        if start_date:
            try:
                s_dt = datetime.strptime(start_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
                query = query.where(Article.created_at >= s_dt)
            except ValueError:
                pass
        if end_date:
            try:
                e_dt = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59, tzinfo=timezone.utc)
                query = query.where(Article.created_at <= e_dt)
            except ValueError:
                pass
    return query


@router.get("/", response_model=List[ArticleResponse])
async def list_articles(
    category: Optional[str] = Query(None, description="Filtrar por categoria (ex: Data Engineering, AI, etc.)"),
    search: Optional[str] = Query(None, description="Busca textual por palavra-chave no título ou resumo"),
    days: Optional[int] = Query(None, description="Filtrar matérias dos últimos N dias (ex: 1 para 24h, 3, 7, 30)"),
    start_date: Optional[str] = Query(None, description="Data inicial no formato YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="Data final no formato YYYY-MM-DD"),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db)
):
    """Retorna os últimos artigos coletados salvos no banco de dados com opção de filtro por categoria, texto e janela de data."""
    query = select(Article).order_by(Article.created_at.desc())

    if category and category != "Todas":
        query = query.where(Article.category == category)

    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            or_(
                Article.title.ilike(search_pattern),
                Article.summary.ilike(search_pattern)
            )
        )

    query = _apply_date_filter(query, days=days, start_date=start_date, end_date=end_date)
    query = query.limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())


@router.post("/recommend", response_model=List[Dict[str, Any]])
async def recommend_top_articles(
    days: Optional[int] = Query(None, description="Filtrar janela de dias para recomendação (ex: 1, 3, 7, 30)"),
    start_date: Optional[str] = Query(None, description="Data inicial YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="Data final YYYY-MM-DD"),
    limit: int = Query(20, ge=5, le=50),
    db: AsyncSession = Depends(get_db)
):
    """Aciona o TrendAgent para analisar artigos dentro da janela de data selecionada e ranquear as melhores recomendações."""
    query = select(Article).order_by(Article.created_at.desc())
    query = _apply_date_filter(query, days=days, start_date=start_date, end_date=end_date)
    query = query.limit(limit)

    result = await db.execute(query)
    articles = list(result.scalars().all())

    # Fallback se a janela de data selecionada não retornar artigos
    if not articles:
        fallback_query = select(Article).order_by(Article.created_at.desc()).limit(limit)
        fb_result = await db.execute(fallback_query)
        articles = list(fb_result.scalars().all())

    articles_data = [
        {
            "id": a.id,
            "title": a.title,
            "url": a.url,
            "category": a.category,
            "summary": a.summary
        }
        for a in articles
    ]

    agent = TrendAgent()
    recommendations = await agent.recommend_articles(articles_data)

    articles_map = {a["id"]: a for a in articles_data}
    enriched = []

    for rec in recommendations:
        art_id = rec.get("article_id")
        if art_id in articles_map:
            item = dict(articles_map[art_id])
            item["score"] = rec.get("score", 80)
            item["reasoning"] = rec.get("reasoning", "")
            item["suggested_angle"] = rec.get("suggested_angle", "Técnico Prático")
            enriched.append(item)

    if not enriched and articles_data:
        for idx, art in enumerate(articles_data[:5]):
            art["score"] = 90 - (idx * 5)
            art["reasoning"] = "Recomendado por relevância recente no banco de dados."
            art["suggested_angle"] = "Técnico Prático"
            enriched.append(art)

    return enriched
