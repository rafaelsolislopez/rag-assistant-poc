"""Esquemas estándar de entrada/salida de la capa de dominio.

`IncomingMessageDTO` desacopla el origen del mensaje (WhatsApp, Telegram, Web,
n8n...) de la capa agéntica: cualquier integración traduce su formato nativo a
este DTO y el agente consume siempre la misma estructura.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class MessageChannel(str, Enum):
    """Canal de origen del mensaje entrante."""

    WHATSAPP = "whatsapp"
    TELEGRAM = "telegram"
    WEB = "web"
    N8N = "n8n"
    API = "api"


class IncomingMessageDTO(BaseModel):
    """DTO estándar de entrada para las consultas al agente.

    Campos:
    - `text`: contenido del mensaje (último turno del usuario).
    - `channel`: canal de origen (`whatsapp`, `telegram`, `web`, `n8n`, `api`).
    - `session_id`: identificador de la conversación (agrupación multi-turno).
    - `user_id`: usuario remoto que origina el mensaje.
    - `metadata`: metadatos arbitrarios del canal (adjuntos, contexto extra).
    - `timestamp`: instante en el que se originó el mensaje (epoch segundos).
    """

    model_config = ConfigDict(strict=True, extra="ignore")

    text: str = Field(min_length=1, description="Contenido del mensaje del usuario.")
    channel: MessageChannel = Field(default=MessageChannel.API, description="Canal de origen.")
    session_id: str | None = Field(default=None, description="Identificador de conversación.")
    user_id: str | None = Field(default=None, description="Usuario remoto.")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Metadatos del canal.")
    timestamp: int | None = Field(default=None, description="Epoch del mensaje (segundos).")
