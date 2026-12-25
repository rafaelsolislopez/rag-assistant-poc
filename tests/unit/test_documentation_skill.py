"""Tests unitarios de la habilidad de documentación técnica (`DocumentationSkill`)."""

import asyncio

import pytest

from app.agent.skills.documentation_skill import DocumentationSkill

pytestmark = pytest.mark.unit


def _run(coro):
    return asyncio.run(coro)


def test_class_diagram_contains_mermaid() -> None:
    """El diagrama de clases debe ser un bloque Mermaid válido."""
    skill = DocumentationSkill()
    result = _run(skill.execute(kind="class_diagram"))

    assert result["kind"] == "class_diagram"
    assert "```mermaid" in result["content"]
    assert "classDiagram" in result["content"]
    assert "AgentHarness" in result["content"]


def test_sequence_diagram() -> None:
    """El diagrama de secuencia debe representar el flujo RAG."""
    skill = DocumentationSkill()
    result = _run(skill.execute(kind="sequence_diagram"))

    assert "sequenceDiagram" in result["content"]
    assert "RetrieverTool" in result["content"]


def test_manuals_are_non_empty() -> None:
    """Todos los manuales deben generar contenido no vacío con título."""
    skill = DocumentationSkill()
    kinds = [
        "user_manual",
        "architecture_manual",
        "testing_manual",
        "security_manual",
        "governance_manual",
    ]

    for kind in kinds:
        result = _run(skill.execute(kind=kind))
        assert result["title"]
        assert result["content"].strip()


def test_governance_manual_contains_matrix_and_cost_traceability() -> None:
    """El manual de gobernanza debe incluir la matriz anti-inyección y costes."""
    skill = DocumentationSkill()
    result = _run(skill.execute(kind="governance_manual"))

    assert "Matriz de prevención de Prompt Injection" in result["content"]
    assert "rails/" in result["content"]
    assert "Trazabilidad de tokens" in result["content"]
    assert "token_usage" in result["content"]
    assert "|" in result["content"]  # contiene tablas


def test_index_lists_kinds() -> None:
    """El índice debe enumerar los documentos disponibles."""
    skill = DocumentationSkill()
    result = _run(skill.execute(kind="index"))

    assert "class_diagram" in result["content"]
    assert "security_manual" in result["content"]


def test_all_combines_documents() -> None:
    """`kind="all"` debe combinar diagramas y manuales en un único documento."""
    skill = DocumentationSkill()
    result = _run(skill.execute(kind="all"))

    assert result["kind"] == "all"
    assert "classDiagram" in result["content"]
    assert "Manual de Testing" in result["content"]


def test_unknown_kind_raises() -> None:
    """Un `kind` desconocido debe lanzar `ValueError`."""
    skill = DocumentationSkill()

    with pytest.raises(ValueError):
        _run(skill.execute(kind="does_not_exist"))
