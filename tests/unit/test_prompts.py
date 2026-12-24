"""Tests unitarios del loader de System Prompts (Pydantic v2)."""

import pytest

from app.agent.prompts.loader import get_prompt_loader

pytestmark = pytest.mark.unit


def test_loader_loads_expected_prompts() -> None:
    """El loader debe validar el YAML y exponer los prompts esperados."""
    data = get_prompt_loader().load()

    assert "system_rag" in data.prompts
    assert "router" in data.prompts
    assert "documentation" in data.prompts


def test_render_system_prompt_is_non_empty() -> None:
    """El prompt renderizado debe incluir descripción e instrucciones."""
    prompt = get_prompt_loader().render_system_prompt("system_rag")

    assert len(prompt) > 100
    assert "Instrucciones:" in prompt


def test_prompt_spec_has_expected_fields() -> None:
    """La especificación del prompt debe contener role, instructions y constraints."""
    spec = get_prompt_loader().get_prompt("system_rag")

    assert spec.role == "system"
    assert spec.instructions
    assert spec.constraints
    assert spec.output_format


def test_get_unknown_prompt_raises_key_error() -> None:
    """Un prompt inexistente debe lanzar KeyError."""
    with pytest.raises(KeyError):
        get_prompt_loader().get_prompt("does_not_exist")
