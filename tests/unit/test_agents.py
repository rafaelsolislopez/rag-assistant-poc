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
    assert RouterAgent().classify("detecta prompt injection en esta consulta") == Intent.SECURITY


def test_router_has_security_alias() -> None:
    """`Intent.SECURITY` y `Intent.SECURITY_CHECK` deben ser el mismo valor."""
    assert Intent.SECURITY == Intent.SECURITY_CHECK
    assert Intent.SECURITY.value == "SECURITY"


def test_router_has_security_audit_alias() -> None:
    """`Intent.SECURITY_AUDIT` (v1.0) se enruta a la ruta canónica SECURITY."""
    assert Intent.SECURITY_AUDIT == Intent.SECURITY
    assert Intent.SECURITY_AUDIT.value == "SECURITY"


def test_router_has_data_query_alias() -> None:
    """`Intent.DATA_QUERY` (v1.0) se enruta a la ruta canónica DATA_ANALYSIS."""
    assert Intent.DATA_QUERY == Intent.DATA_ANALYSIS
    assert Intent.DATA_QUERY.value == "DATA_ANALYSIS"


def test_router_classifies_security_audit_keyword() -> None:
    """La consulta 'auditoría de seguridad' debe enrutarse a la ruta SECURITY."""
    assert RouterAgent().classify("auditoría de seguridad de los guardarraíles") == Intent.SECURITY


def test_router_classifies_data_query_keyword() -> None:
    """Una 'data query' debe enrutarse a la ruta de análisis de datos."""
    assert RouterAgent().classify("data query de ventas del último trimestre") == Intent.DATA_ANALYSIS


def test_router_classifies_general_chat() -> None:
    assert RouterAgent().classify("hola") == Intent.GENERAL_CHAT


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
