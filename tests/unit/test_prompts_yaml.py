"""Tests unitarios de la gobernanza de prompts (`prompts.yaml`) y su loader.

Verifica el contrato externalizado de System Prompts (Clean Architecture: la
capa agéntica depende del fichero YAML, no de prompts hardcodeados):

- `role`, `description`, `instructions`, `constraints` y `output_format`
  presentes en **todos** los prompts del multi-agente.
- `output_format` con JSON Schema 2020-12 (sistema RAG) y enum de intenciones
  (Router).
- Loader singleton (Pydantic v2) e inyección de variables en runtime.
"""

import pytest

from app.agent.prompts.loader import PromptLoader, get_prompt_loader

pytestmark = pytest.mark.unit

REQUIRED_PROMPTS = {
    "system_rag",
    "router",
    "documentation",
    "rag_agent",
    "data_analysis",
    "security",
    "guard",
}

REQUIRED_SECTIONS = ("role", "description", "instructions", "constraints", "output_format")


def test_loader_is_singleton() -> None:
    """El loader singleton debe devolver siempre la misma instancia."""
    assert get_prompt_loader() is get_prompt_loader()


def test_yaml_loads_and_extends_expected_prompts() -> None:
    """El YAML debe contener, como mínimo, los prompts de todos los roles."""
    data = get_prompt_loader().load()
    assert REQUIRED_PROMPTS.issubset(data.prompts)


def test_every_prompt_spec_has_required_sections() -> None:
    """Cada especificación debe incluir todas las secciones del contrato."""
    data = get_prompt_loader().load()
    for name, spec in data.prompts.items():
        for section in REQUIRED_SECTIONS:
            assert getattr(spec, section) is not None, f"prompt '{name}' sin '{section}'"
        assert spec.role == "system", f"prompt '{name}' con role inesperado"
        assert spec.description.strip(), f"prompt '{name}' sin description"
        assert spec.instructions, f"prompt '{name}' sin instructions"
        assert spec.constraints, f"prompt '{name}' sin constraints"
        assert spec.output_format, f"prompt '{name}' sin output_format"
        assert all(str(item).strip() for item in spec.instructions), f"prompt '{name}' con instrucción vacía"
        assert all(str(item).strip() for item in spec.constraints), f"prompt '{name}' con constraint vacía"


def test_system_rag_output_format_is_json_schema() -> None:
    """El output_format de `system_rag` debe ser un JSON Schema 2020-12."""
    schema = get_prompt_loader().get_prompt("system_rag").output_format["schema"]
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert set(schema["required"]) == {"answer", "sources"}
    assert "answer" in schema["properties"]
    assert "sources" in schema["properties"]


def test_router_prompt_declares_intents_plus_aliases() -> None:
    """El Router debe declarar las intenciones canónicas y sus aliases v1.0."""
    values = get_prompt_loader().get_prompt("router").output_format["values"]
    assert "RAG_SEARCH" in values
    assert "DOCUMENTATION" in values
    assert "DATA_ANALYSIS" in values and "DATA_QUERY" in values
    assert "SECURITY" in values and "SECURITY_AUDIT" in values
    assert "GENERAL_CHAT" in values


def test_render_system_prompt_is_concise_and_stable() -> None:
    """El render compone descripción + instrucciones + restricciones + formato."""
    prompt = get_prompt_loader().render_system_prompt("system_rag")
    assert len(prompt) > 100
    assert "Instrucciones:" in prompt
    assert "Restricciones:" in prompt
    assert "Formato de salida:" in prompt


def test_render_injects_runtime_variables() -> None:
    """`render_system_prompt(name, top_k=...)` debe captar variables en runtime."""
    rendered = get_prompt_loader().render_system_prompt("system_rag", top_k=8)
    assert "Instrucciones:" in rendered  # el render no se rompe con variables


def test_inject_substitutes_known_variable_only() -> None:
    """Las variables conocidas se sustituyen; las desconocidas se conservan."""
    out = PromptLoader._inject("Recupera top {top_k}. Otro {unknown}.", {"top_k": 8})
    assert "top 8" in out
    assert "{unknown}" in out


def test_inject_keeps_json_braces() -> None:
    """La inyección no debe romper claves JSON/YAML con `{` y `}`."""
    text = 'Formato: {"answer": "string", "sources": [{ "id": "doc:0" }]}'
    out = PromptLoader._inject(text, {"top_k": 8})
    assert '{"answer": "string", "sources": [{ "id": "doc:0" }]}' in out


def test_unknown_prompt_raises_key_error() -> None:
    """Un prompt inexistente debe lanzar KeyError explícito."""
    with pytest.raises(KeyError):
        get_prompt_loader().get_prompt("no_existe")
