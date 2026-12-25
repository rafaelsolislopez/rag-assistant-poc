"""Tests unitarios de la configuración central (`app/core/config.py`)."""

import pytest

from app.core.config import Settings

pytestmark = pytest.mark.unit


def _settings(**overrides) -> Settings:
    base = {
        "_env_file": None,
        "llm_backend": "fallback",
        "openai_api_key": None,
        "llm_api_key": None,
        "llm_base_url": None,
    }
    base.update(overrides)
    return Settings(**base)


def test_settings_defaults() -> None:
    """Los valores por defecto deben reflejar la configuración base."""
    s = _settings()
    assert s.app_version == "1.0.0"
    assert s.vector_store_backend == "memory"
    assert s.embedding_backend == "hash"
    assert s.llm_backend == "fallback"
    assert s.retriever_top_k == 4
    assert s.max_retries == 2
    assert s.chroma_host == "chromadb"
    assert s.chroma_port == 8000
    assert s.collection_name == "documents"


def test_settings_llm_env_mapping() -> None:
    """Los campos de LLM deben mapearse a UPPER_SNAKE_CASE de pydantic-settings."""
    s = _settings(
        llm_backend="openai",
        llm_model="gpt-test",
        llm_base_url="http://gw:8080/v1",
        llm_api_key="sk-shared",
        openai_model="gpt-4o-mini",
        deepseek_model="deepseek-chat",
    )
    assert s.llm_backend == "openai"
    assert s.llm_model == "gpt-test"
    assert s.llm_base_url == "http://gw:8080/v1"
    assert s.llm_api_key == "sk-shared"


def test_settings_accept_extra_env(monkeypatch) -> None:
    """Variables extra del entorno no deben romper `Settings` (extra="ignore")."""
    monkeypatch.setenv("UNRELATED_VAR", "value")
    s = Settings(_env_file=None)
    assert s.environment == "local"


def test_settings_strict_typed_port() -> None:
    """El puerto debe tiparse como entero."""
    s = _settings(port=9000)
    assert isinstance(s.port, int)
    assert s.port == 9000
