"""Tests unitarios de la LLM Factory híbrida y sus proveedores.

Cubre la selección de backend desde configuración (`fallback`, `ollama`,
`openai`, `deepseek`), el uso de `LLM_API_KEY`/`LLM_BASE_URL` compartidos, la
inyección de un cliente HTTP para los tests y el streaming de `OpenAILLM`.
"""

import asyncio
import json

import httpx
import pytest

from app.agent.llm import FallbackLLM, LLMProvider, OllamaLLM, OpenAILLM
from app.agent.llm_factory import LLMFactory
from app.core.config import Settings

pytestmark = pytest.mark.unit


def _settings(**overrides) -> Settings:
    """Construye Settings aislado (sin .env) con los valores indicados."""
    base = {
        "_env_file": None,
        "llm_backend": "fallback",
        "llm_model": "llama3.2",
        "llm_base_url": None,
        "llm_api_key": None,
        "ollama_base_url": "http://ollama:11434",
        "openai_api_key": None,
        "openai_model": "gpt-4o-mini",
        "openai_base_url": None,
        "deepseek_api_key": None,
        "deepseek_model": "deepseek-chat",
        "deepseek_base_url": "https://api.deepseek.com/v1",
    }
    base.update(overrides)
    return Settings(**base)


def test_factory_defaults_to_fallback() -> None:
    """Con `llm_backend` por defecto debe devolver `FallbackLLM`."""
    provider = LLMFactory(_settings()).create()
    assert isinstance(provider, FallbackLLM)


def test_every_backend_satisfies_provider_contract() -> None:
    """Cualquier backend (Cloud u Ollama) debe cumplir el contrato `LLMProvider`.

    Garantiza que la conmutación entre proveedores no rompe la interfaz que
    consume la capa agéntica (`generate`/`stream`).
    """
    providers = [
        LLMFactory(_settings()).create(),
        LLMFactory(_settings(llm_backend="ollama", ollama_base_url="http://ollama:11434")).create(),
        LLMFactory(_settings(llm_backend="openai", openai_api_key="sk-test", llm_base_url="http://gw/v1")).create(),
        LLMFactory(_settings(llm_backend="deepseek", deepseek_api_key="sk-deep")).create(),
    ]
    assert len(providers) == 4
    for provider in providers:
        assert isinstance(provider, LLMProvider)
        assert callable(provider.generate) and callable(provider.stream)


def test_factory_selects_ollama() -> None:
    """Con `llm_backend=ollama` debe devolver `OllamaLLM` contra LLM_BASE_URL."""
    settings = _settings(llm_backend="ollama", llm_base_url="http://ollama-vm:11434")
    provider = LLMFactory(settings).create()
    assert isinstance(provider, OllamaLLM)
    assert provider._base_url == "http://ollama-vm:11434"
    assert provider._model == "llama3.2"


def test_factory_openai_requires_key() -> None:
    """`llm_backend=openai` sin API key debe lanzar ValueError."""
    with pytest.raises(ValueError):
        LLMFactory(_settings(llm_backend="openai")).create()


def test_factory_openai_with_shared_key() -> None:
    """`openai` con `LLM_API_KEY` compartido crea `OpenAILLM`."""
    settings = _settings(llm_backend="openai", llm_api_key="sk-shared", llm_base_url="http://gw:8080/v1")
    provider = LLMFactory(settings).create()
    assert isinstance(provider, OpenAILLM)
    assert provider._base_url == "http://gw:8080/v1"
    assert provider._api_key == "sk-shared"


def test_factory_deepseek_with_specific_key() -> None:
    """`deepseek` con `DEEPSEEK_API_KEY` crea `OpenAILLM` contra DeepSeek."""
    settings = _settings(llm_backend="deepseek", deepseek_api_key="sk-deepseek")
    provider = LLMFactory(settings).create()
    assert isinstance(provider, OpenAILLM)
    assert provider._base_url == "https://api.deepseek.com/v1"
    assert provider._api_key == "sk-deepseek"


def test_factory_deepseek_raises_without_key() -> None:
    """`deepseek` sin clave debe fallar explícitamente."""
    with pytest.raises(ValueError):
        LLMFactory(_settings(llm_backend="deepseek")).create()


def test_factory_unknown_backend_raises() -> None:
    """Un backend desconocido debe lanzar ValueError con los válidos."""
    with pytest.raises(ValueError):
        LLMFactory(_settings(llm_backend="gemini")).create()


def test_factory_ollama_with_api_key() -> None:
    """`ollama` con `OLLAMA_API_KEY` crea `OllamaLLM` con autenticación Bearer."""
    settings = _settings(
        llm_backend="ollama",
        ollama_base_url="http://ollama-vm:11434",
        ollama_api_key="ok-ollama",
    )
    provider = LLMFactory(settings).create()
    assert isinstance(provider, OllamaLLM)
    assert provider._api_key == "ok-ollama"


def test_factory_ollama_shared_key_wins() -> None:
    """La `LLM_API_KEY` compartida tiene prioridad sobre `OLLAMA_API_KEY`."""
    settings = _settings(
        llm_backend="ollama",
        llm_base_url="http://vm:11434",
        llm_api_key="sk-shared",
        ollama_api_key="ok-ollama",
    )
    provider = LLMFactory(settings).create()
    assert isinstance(provider, OllamaLLM)
    assert provider._api_key == "sk-shared"


def test_factory_describe_reports_ollama_auth() -> None:
    """`describe()` debe informar de si el backend Ollama usa autenticación."""
    desc = LLMFactory(
        _settings(llm_backend="ollama", ollama_api_key="ok-ollama", llm_base_url="http://vm:11434")
    ).describe()
    assert desc["backend"] == "ollama"
    assert desc["auth"] == "bearer"
    assert LLMFactory(_settings(llm_backend="ollama")).describe()["auth"] == "none"


def test_ollama_llm_sends_bearer_token() -> None:
    """`OllamaLLM` debe enviar `Authorization: Bearer` cuando hay API key."""
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["auth"] = request.headers.get("Authorization")
        captured["url"] = str(request.url)
        return httpx.Response(200, json={"response": "ok"})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    llm = OllamaLLM(
        base_url="http://ollama:11434",
        model="llama3.2",
        api_key="k-secret",
        http_client=client,
    )

    async def _run() -> str:
        return await llm.generate("hola")

    assert asyncio.run(_run()) == "ok"
    assert captured["auth"] == "Bearer k-secret"
    assert captured["url"] == "http://ollama:11434/api/generate"


async def _openai_generate_with_transport(settings, chunks) -> OpenAILLM:
    """Crea un `OpenAILLM` con `httpx.MockTransport` para los tests."""

    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        if payload.get("stream"):
            lines = "".join(
                f'data: {json.dumps({"choices": [{"delta": {"content": chunk}}]})}\n' for chunk in chunks
            )
            lines += "data: [DONE]\n\n"
            return httpx.Response(200, text=lines)
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "".join(chunks)}}]},
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    llm = OpenAILLM(api_key="sk-test", model="gpt-test", base_url="http://test/v1", http_client=client)
    return llm


def test_openai_llm_generate() -> None:
    """`generate` devuelve el contenido del primer choice de la API."""

    async def _run() -> str:
        llm = await _openai_generate_with_transport(None, ["hola", " mundo"])
        return await llm.generate("¿hola?")

    assert asyncio.run(_run()) == "hola mundo"


def test_openai_llm_stream_by_delta() -> None:
    """`stream` emite los deltas de los choices en orden."""

    async def _run() -> list[str]:
        llm = await _openai_generate_with_transport(None, ["Hola", " ", "mundo"])
        return [token async for token in llm.stream("¿hola?")]

    assert asyncio.run(_run()) == ["Hola", " ", "mundo"]
