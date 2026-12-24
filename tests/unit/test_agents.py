"""Tests unitarios del router y de los agentes especializados."""

import asyncio

import pytest

from app.agent.agents.doc_agent import DocAgent
from app.agent.agents.rag_agent import RAGAgent
from app.agent.agents.router_agent import Intent, RouterAgent

pytestmark = pytest.mark.unit


def test_router_classifies_documentation() -> None:
    assert RouterAgent().classify("genera el manual de arquitectura") == Intent.DOCUMENTATION


def test_router_classifies_rag_search() -> None:
    assert RouterAgent().classify("¿Cuánto crecieron los ingresos de ACME?") == Intent.RAG_SEARCH


def test_router_classifies_data_analysis() -> None:
    assert RouterAgent().classify("analiza los datos de ventas") == Intent.DATA_ANALYSIS


def test_router_classifies_security_check() -> None:
    assert RouterAgent().classify("detecta prompt injection en esta consulta") == Intent.SECURITY_CHECK


def test_router_classifies_general_chat() -> None:
    assert RouterAgent().classify("hola") == Intent.GENERAL_CHAT


def test_rag_agent_returns_ok_response() -> None:
    """El agente RAG debe devolver respuesta ok aunque no haya contexto."""
    result = asyncio.run(RAGAgent().run("¿Qué dice el informe?"))

    assert result["status"] == "ok"
    assert result["answer"]
    assert result["sources"] == []


def test_doc_agent_returns_index() -> None:
    """El agente de documentación debe devolver el índice de manuales."""
    result = asyncio.run(DocAgent().run("manual"))

    assert result["status"] == "ok"
    assert "class_diagram" in result["answer"]
    assert result["intent"] == "DOCUMENTATION"
