"""Tests unitarios de la trazabilidad de tokens (`app/agent/token_usage.py`)."""

import pytest

from app.agent.token_usage import TokenUsage, compute_usage, estimate_tokens

pytestmark = pytest.mark.unit


def test_estimate_tokens_non_empty() -> None:
    """Un texto no vacío produce al menos 1 token estimado."""
    assert estimate_tokens("hola") >= 1
    assert estimate_tokens("a" * 8) >= 2  # 8 chars / 4 ≈ 2


def test_estimate_tokens_empty() -> None:
    """El texto vacío produce 0 tokens."""
    assert estimate_tokens("") == 0
    assert estimate_tokens(None) == 0


def test_compute_usage_totals() -> None:
    """`compute_usage` suma prompt + completado en total."""
    usage = compute_usage("pregunta del usuario", "respuesta generada")
    assert usage.prompt_tokens >= 1
    assert usage.completion_tokens >= 1
    assert usage.total_tokens == usage.prompt_tokens + usage.completion_tokens


def test_token_usage_to_dict() -> None:
    """`to_dict` devuelve un diccionario serializable con las tres claves."""
    usage = TokenUsage(prompt_tokens=10, completion_tokens=5, total_tokens=15)
    payload = usage.to_dict()
    assert payload == {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}
