"""Endpoint de consulta al agente RAG de la API v1."""

from fastapi import APIRouter, HTTPException, status

from app.agent.harness import AgentHarness
from app.api.v1.schemas import QueryRequest, QueryResponse

router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def query(payload: QueryRequest) -> QueryResponse:
    """Enruta una consulta del usuario a la capa agéntica y devuelve la respuesta."""
    harness = AgentHarness()
    result = await harness.run(payload.question)

    if result.get("status") == "rejected":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result)
    if result.get("status") == "error":
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=result)

    return QueryResponse(**result)
