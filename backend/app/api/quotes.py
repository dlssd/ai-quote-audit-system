from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request

from app.schemas.quote import (
    AnalyzeQuoteRequest,
    ConfirmQuoteRequest,
    QuoteListResponse,
    QuoteResponse,
    QuoteStatus,
)
from app.services.quote_service import QuoteService


router = APIRouter(prefix="/api/quotes", tags=["quotes"])


def get_quote_service(request: Request) -> QuoteService:
    return QuoteService(request.app.state.quote_repository, request.app.state.ai_extractor)


QuoteServiceDependency = Annotated[QuoteService, Depends(get_quote_service)]


@router.post("/analyze", response_model=QuoteResponse, status_code=201)
def analyze_quote(payload: AnalyzeQuoteRequest, service: QuoteServiceDependency) -> QuoteResponse:
    return service.analyze(payload.raw_text)


@router.put("/{quote_id}/confirm", response_model=QuoteResponse)
def confirm_quote(
    quote_id: int, payload: ConfirmQuoteRequest, service: QuoteServiceDependency
) -> QuoteResponse:
    return service.confirm(quote_id, payload.confirmed_result)


@router.get("", response_model=QuoteListResponse)
def list_quotes(
    service: QuoteServiceDependency,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    status: QuoteStatus | None = None,
) -> QuoteListResponse:
    items, total = service.repository.list(limit, offset, status)
    return QuoteListResponse(items=items, total=total, limit=limit, offset=offset)
