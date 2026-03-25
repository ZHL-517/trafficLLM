"""Query route: delegates to decision agent."""
from fastapi import APIRouter, HTTPException

from app.backend.api.schemas import QueryRequest, QueryResponse
from app.backend.services.query_service import query_agent

router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def query(req: QueryRequest) -> QueryResponse:
    try:
        result = await query_agent(req.question)
        return QueryResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"query failed: {exc}") from exc
