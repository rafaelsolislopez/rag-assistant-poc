"""Tests unitarios del DTO estándar de entrada (`app/schemas/message.py`)."""

import pytest

from app.schemas.message import IncomingMessageDTO, MessageChannel

pytestmark = pytest.mark.unit


def test_incoming_message_dto_minimal() -> None:
    """Un mensaje mínimo solo exige `text`; el canal por defecto es API."""
    dto = IncomingMessageDTO(text="¿Qué dice el informe?")
    assert dto.text == "¿Qué dice el informe?"
    assert dto.channel == MessageChannel.API
    assert dto.session_id is None
    assert dto.metadata == {}


def test_incoming_message_dto_full() -> None:
    """Un mensaje completo con canal, sesión y metadatos se valida correctamente."""
    dto = IncomingMessageDTO(
        text="hola",
        channel=MessageChannel.WHATSAPP,
        session_id="sess-1",
        user_id="user-7",
        metadata={"language": "es"},
        timestamp=1700000000,
    )
    assert dto.channel == MessageChannel.WHATSAPP
    assert dto.session_id == "sess-1"
    assert dto.user_id == "user-7"
    assert dto.metadata["language"] == "es"
    assert dto.timestamp == 1700000000


def test_incoming_message_dto_rejects_empty_text() -> None:
    """`text` vacío debe rechazarse (min_length=1)."""
    with pytest.raises(ValueError):
        IncomingMessageDTO(text="")


def test_incoming_message_dto_channel_values() -> None:
    """El enum expone los canales de integración soportados."""
    expected = {"whatsapp", "telegram", "web", "n8n", "api"}
    assert {c.value for c in MessageChannel} == expected


def test_incoming_message_dto_decouples_source() -> None:
    """Un origen n8n/Web se normaliza al mismo DTO que la API."""
    from_n8n = IncomingMessageDTO(text="q", channel=MessageChannel.N8N)
    from_web = IncomingMessageDTO(text="q", channel=MessageChannel.WEB)
    assert from_n8n.text == from_web.text
    assert from_n8n.channel != from_web.channel
