"""Endpoint de ingesta de documentos de la API v1."""

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.agent.skills.ingestion_skill import get_ingestion_skill
from app.api.v1.schemas import DocumentIngestResponse

router = APIRouter(tags=["documents"])


@router.post(
    "/documents/ingest",
    response_model=DocumentIngestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def ingest_document(file: UploadFile = File(...)) -> DocumentIngestResponse:
    """Sube un documento, lo fragmenta, lo embebe y lo indexa en el vector store."""
    content = await file.read()
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="empty file")

    filename = file.filename or "document.txt"
    skill = get_ingestion_skill()
    result = await skill.execute(content=content, filename=filename)

    return DocumentIngestResponse(
        status="ok",
        document_id=result["document_id"],
        filename=filename,
        chunks=result["chunks"],
    )
