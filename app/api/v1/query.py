"""Endpoint de consulta al agente RAG de la API v1 (JSON o streaming SSE)."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse

from app.agent.harness import AgentHarness, get_harness
from app.api.v1.schemas import QueryRequest, QueryResponse

router = APIRouter(tags=["query"])


def _format_sse(event_name: str | None, data: object) -> str:
    """Formatea un evento como frame de Server-Sent Events."""
    lines: list[str] = []
    if event_name:
        lines.append(f"event: {event_name}")
    lines.append(f"data: {json.dumps(data, ensure_ascii=False)}")
    return "\n".join(lines) + "\n\n"


async def _sse_stream(harness: AgentHarness, question: str) -> AsyncIterator[str]:
    """Convierte los eventos del arnés en frames SSE."""
    async for event in harness.run_stream(question):
        yield _format_sse(event.get("event"), event.get("data"))


@router.post("/query")
async def query(payload: QueryRequest):
    """Atiende una consulta: en JSON, o como flujo SSE si `stream=True`."""
    harness = get_harness()

    if payload.stream:
        return StreamingResponse(
            _sse_stream(harness, payload.question),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    result = await harness.run(payload.question)

    if result.get("status") == "rejected":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result)
    if result.get("status") == "error":
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=result)

    return QueryResponse(**result)
