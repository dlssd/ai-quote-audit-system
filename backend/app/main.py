from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.ai.base import AIExtractor
from app.ai.factory import create_ai_extractor
from app.api.quotes import router as quotes_router
from app.core.config import get_ai_settings, get_database_path
from app.core.exceptions import AppError
from app.db.repository import QuoteRepository


def create_app(
    database_path: Path | None = None,
    ai_extractor: AIExtractor | None = None,
) -> FastAPI:
    repository = QuoteRepository(database_path or get_database_path())

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        repository.initialize()
        yield

    app = FastAPI(
        title="企业 AI 智能报价审核系统 API",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.quote_repository = repository
    app.state.ai_extractor = ai_extractor or create_ai_extractor(get_ai_settings())
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "OPTIONS"],
        allow_headers=["Content-Type"],
    )
    app.include_router(quotes_router)

    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message, "details": None}},
        )

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
