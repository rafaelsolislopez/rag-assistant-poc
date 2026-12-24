"""Tests unitarios de la capa agéntica de runtime (enfoque TDD)."""

import asyncio

import pytest

from app.agent.harness import AgentHarness
from app.agent.rails.input_rails import validate_user_input
from app.agent.rails.output_rails import validate_agent_output
from app.agent.tools.retriever_tool import search_vector_store

# Los tests de este módulo son unitarios.
pytestmark = pytest.mark.unit


def test_input_rails_accepts_valid_text() -> None:
    assert validate_user_input("¿Qué dice el informe?") is True


def test_input_rails_rejects_blank_text() -> None:
    assert validate_user_input("") is False
    assert validate_user_input("   ") is False


def test_output_rails_accepts_valid_response() -> None:
    assert validate_agent_output({"answer": "hola"}) is True


def test_output_rails_rejects_invalid_response() -> None:
    assert validate_agent_output({}) is False
    assert validate_agent_output({"answer": 123}) is False


def test_search_vector_store_placeholder_returns_empty_list() -> None:
    assert asyncio.run(search_vector_store("query")) == []


def test_harness_run_returns_placeholder_answer() -> None:
    harness = AgentHarness()
    response = asyncio.run(harness.run("Hola"))
    assert response["status"] == "ok"
    assert response["answer"]


def test_harness_run_rejects_blank_input() -> None:
    harness = AgentHarness()
    response = asyncio.run(harness.run("   "))
    assert response["status"] == "rejected"
