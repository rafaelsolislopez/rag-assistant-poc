"""Esquemas Pydantic v2 (modo estricto) de la API v1.

Todos los esquemas de entrada usan `extra="forbid"` y `strict=True` para
rechazar campos desconocidos y coerciones implícitas de tipos.
"""

from pydantic import BaseModel, ConfigDict, Field


class ItemCreate(BaseModel):
    """Carga para crear un elemento."""

    model_config = ConfigDict(strict=True, extra="forbid")

    name: str
    description: str = ""


class ItemUpdate(BaseModel):
    """Carga para actualizar (parcialmente) un elemento."""

    model_config = ConfigDict(strict=True, extra="forbid")

    name: str | None = None
    description: str | None = None


class ItemResponse(BaseModel):
    """Representación pública de un elemento persistido."""

    model_config = ConfigDict(strict=True)

    id: str
    name: str
    description: str


class QueryRequest(BaseModel):
    """Carga de una consulta al agente RAG."""

    model_config = ConfigDict(strict=True, extra="forbid")

    question: str
    stream: bool = False


class QueryResponse(BaseModel):
    """Respuesta normalizada del agente RAG."""

    model_config = ConfigDict(strict=True)

    status: str
    answer: str
    sources: list[dict] = Field(default_factory=list)
    intent: str | None = None
    usage: dict | None = None
    trace: list[dict] = Field(default_factory=list)


class DocumentIngestResponse(BaseModel):
    """Respuesta de la ingesta de un documento."""

    model_config = ConfigDict(strict=True)

    status: str
    document_id: str
    filename: str
    chunks: int


class DocumentationResponse(BaseModel):
    """Respuesta de documentación técnica generada."""

    model_config = ConfigDict(strict=True)

    kind: str
    title: str
    format: str
    content: str
