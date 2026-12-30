"""Tests unitarios de los agentes especializados (RAG y Documentación).

El `RouterAgent` y la delegación por intención tienen su suite dedicada en
`test_router_agent.py`.
"""

import asyncio

import pytest

from app.agent.agents.doc_agent import DocAgent
from app.agent.agents.rag_agent import RAGAgent

pytestmark = pytest.mark.unit


def test_doc_agent_detects_diagram_kind() -> None:
    """El DocAgent debe elegir el diagrama de clases cuando se pide UML."""
    result = asyncio.run(DocAgent().run("genera el diagrama de clases de la arquitectura"))
    assert result["status"] == "ok"
    assert result["kind"] == "class_diagram"
    assert "classDiagram" in result["answer"]


def test_doc_agent_detects_governance_manual() -> None:
    """El DocAgent debe devolver el manual de gobernanza al pedirlo."""
    result = asyncio.run(DocAgent().run("genera el manual de gobernanza agéntica"))
    assert result["kind"] == "governance_manual"
    assert "Gobernanza" in result["answer"]


def test_doc_agent_returns_index() -> None:
    """El agente de documentación debe devolver el índice de manuales."""
    result = asyncio.run(DocAgent().run("manual"))

    assert result["status"] == "ok"
    assert "class_diagram" in result["answer"]
    assert result["intent"] == "DOCUMENTATION"


def test_rag_agent_returns_ok_response() -> None:
    """El agente RAG debe devolver respuesta ok aunque no haya contexto."""
    result = asyncio.run(RAGAgent().run("¿Qué dice el informe?"))

    assert result["status"] == "ok"
    assert result["answer"]
    assert result["sources"] == []

