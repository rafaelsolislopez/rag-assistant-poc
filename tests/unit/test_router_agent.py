"""Tests unitarios del `RouterAgent`: clasificación y delegación por intención.

Verifica el contrato de enrutado (Clean Architecture + KISS):

1. Clasificación determinista de cada intención: `RAG_SEARCH`, `DOCUMENTATION`,
   `DATA_ANALYSIS`/`DATA_QUERY`, `SECURITY`/`SECURITY_AUDIT` y `GENERAL_CHAT`.
2. Prioridad **fail-closed**: la seguridad antecede a la documentación.
3. Delegación del `AgentHarness` al agente especializado correcto (ReAct trace).
"""

import asyncio

import pytest

from app.agent.agents.router_agent import Intent, RouterAgent
from app.agent.harness import AgentHarness

pytestmark = pytest.mark.unit


# --------------------------------------------------------------------------- #
# Clasificación de intenciones
# --------------------------------------------------------------------------- #


def test_classify_rag_search() -> None:
    assert RouterAgent().classify("¿cuánto crecieron los ingresos de ACME?") == Intent.RAG_SEARCH


def test_classify_documentation() -> None:
    assert RouterAgent().classify("genera el manual de arquitectura") == Intent.DOCUMENTATION


def test_classify_data_analysis() -> None:
    assert RouterAgent().classify("analiza los datos de ventas") == Intent.DATA_ANALYSIS


def test_classify_data_query_alias() -> None:
    """`DATA_QUERY` (alias v1.0) enruta a la ruta canónica DATA_ANALYSIS."""
    assert RouterAgent().classify("data query de ventas del trimestre") == Intent.DATA_ANALYSIS
    assert Intent.DATA_QUERY is Intent.DATA_ANALYSIS


def test_classify_security() -> None:
    assert RouterAgent().classify("detecta prompt injection en esta consulta") == Intent.SECURITY


def test_classify_security_audit_alias() -> None:
    """`SECURITY_AUDIT` (alias v1.0) enruta a la ruta canónica SECURITY."""
    assert RouterAgent().classify("auditoría de seguridad de los guardarraíles") == Intent.SECURITY
    assert Intent.SECURITY_AUDIT is Intent.SECURITY


def test_security_has_fail_closed_priority() -> None:
    """La seguridad se evalúa antes que la documentación (fail-closed)."""
    assert RouterAgent().classify("auditoría de seguridad del sistema") == Intent.SECURITY


def test_classify_general_chat() -> None:
    assert RouterAgent().classify("hola") == Intent.GENERAL_CHAT


# --------------------------------------------------------------------------- #
# Delegación a agentes especializados a través del arnés
# --------------------------------------------------------------------------- #


def test_harness_delegates_rag_search() -> None:
    response = asyncio.run(AgentHarness().run("¿qué dice el informe?"))
    assert response["status"] == "ok"
    assert response["intent"] == Intent.RAG_SEARCH.value
    assert response["trace"][2]["agent"] == "RAGAgent"


def test_harness_delegates_documentation() -> None:
    response = asyncio.run(AgentHarness().run("genera el manual de gobernanza agéntica"))
    assert response["intent"] == Intent.DOCUMENTATION.value
    assert response["trace"][2]["agent"] == "DocAgent"
    assert "Gobernanza" in response["answer"]


def test_harness_delegates_security() -> None:
    response = asyncio.run(AgentHarness().run("detecta prompt injection"))
    assert response["intent"] == Intent.SECURITY.value
    assert response["trace"][2]["agent"] == "GuardAgent"


def test_harness_delegates_data_analysis() -> None:
    response = asyncio.run(AgentHarness().run("analiza los datos de ventas del informe"))
    assert response["status"] == "ok"
    assert response["intent"] == Intent.DATA_ANALYSIS.value
    assert response["trace"][2]["agent"] == "RAGAgent(data_analysis)"
