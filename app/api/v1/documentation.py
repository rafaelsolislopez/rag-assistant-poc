"""Endpoint de documentación técnica generada por el `DocumentationSkill`."""

from fastapi import APIRouter, HTTPException, status

from app.agent.skills.documentation_skill import get_documentation_skill
from app.api.v1.schemas import DocumentationResponse

router = APIRouter(tags=["documentation"])


@router.get("/documentation", response_model=DocumentationResponse)
async def documentation_index() -> DocumentationResponse:
    """Devuelve el índice de la documentación disponible."""
    skill = get_documentation_skill()
    result = await skill.execute(kind="index")
    return DocumentationResponse(**result)


@router.get("/documentation/{kind}", response_model=DocumentationResponse)
async def documentation_kind(kind: str) -> DocumentationResponse:
    """Devuelve el documento técnico solicitado (manual o diagrama)."""
    skill = get_documentation_skill()
    try:
        result = await skill.execute(kind=kind)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return DocumentationResponse(**result)
