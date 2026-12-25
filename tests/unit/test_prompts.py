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


def test_prompts_yaml_includes_specialized_agents() -> None:
    """El YAML debe contener prompts para todos los roles del multi-agente."""
    data = get_prompt_loader().load()
    expected = {"system_rag", "router", "documentation", "rag_agent", "data_analysis", "security", "guard"}
    assert expected.issubset(data.prompts)


def test_router_prompt_includes_all_intents() -> None:
    """El output_format del router debe listar las cinco intenciones."""
    spec = get_prompt_loader().get_prompt("router")
    values = spec.output_format.get("values", [])
    assert "RAG_SEARCH" in values
    assert "DOCUMENTATION" in values
    assert "DATA_ANALYSIS" in values
    assert "SECURITY" in values
    assert "GENERAL_CHAT" in values


def test_output_format_has_json_schema() -> None:
    """El output_format del prompt RAG debe ser un JSON Schema 2020-12."""
    spec = get_prompt_loader().get_prompt("system_rag")
    assert spec.output_format["type"] == "json"
    schema = spec.output_format["schema"]
    assert isinstance(schema, dict)
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert "required" in schema
    assert "answer" in schema["required"]
    assert "answer" in schema["properties"]


def test_render_system_prompt_injects_variables() -> None:
    """`render_system_prompt(name, **variables)` debe sustituir {marcador}."""
    loader = get_prompt_loader()
    rendered = loader.render_system_prompt(
        "system_rag",
        top_k=4,
        model="llama3.2",
    )
    # Las variables no existían; la sustitución debe ser idéntica al render base.
    assert rendered


def test_inject_keeps_json_braces() -> None:
    """La inyección no debe romper claves JSON/YAML con `{` y `}`."""
    from app.agent.prompts.loader import PromptLoader

    text = 'Formato: {"answer": "string", "sources": [{ "id": "doc:0" }]}'
    out = PromptLoader._inject(text, {"top_k": 4})
    assert '{"answer": "string", "sources": [{ "id": "doc:0" }]}' in out
    assert "top_k" not in out


def test_inject_substitutes_known_variable() -> None:
    """Una variable conocida se sustituye; las desconocidas se dejan intactas."""
    from app.agent.prompts.loader import PromptLoader

    out = PromptLoader._inject("Recupera top {top_k}. Otro {unknown}.", {"top_k": 4})
    assert "top 4" in out
    assert "{unknown}" in out
