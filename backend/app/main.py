from contextlib import asynccontextmanager
from fastapi import FastAPI
from backend.app.core.config import settings
from backend.app.core.logging import configure_logging, logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("Application starting", env=settings.ENVIRONMENT)
    try:
        from backend.app.db.init_db import init_db
        await init_db()
    except Exception as e:
        logger.warning("Could not auto-initialize DB on startup (Is Postgres running?)", error=str(e))
    yield
    logger.info("Application shutdown complete")


app = FastAPI(
    title="LinkedIn Growth Engine API",
    description="Motor de Coleta, Inteligência e Gerenciamento de Posts para LinkedIn",
    version="0.1.0",
    lifespan=lifespan,
)


from backend.app.api.sources_router import router as sources_router
from backend.app.api.collector_router import router as collector_router
from backend.app.api.posts_router import router as posts_router
from backend.app.api.articles_router import router as articles_router
from backend.app.api.logs_router import router as logs_router

app.include_router(sources_router)
app.include_router(collector_router)
app.include_router(posts_router)
app.include_router(articles_router)
app.include_router(logs_router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "app": "LinkedIn Growth Engine API",
        "version": "0.1.0"
    }
