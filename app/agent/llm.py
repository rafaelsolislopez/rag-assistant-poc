"""Proveedores de LLM: abstracción e implementaciones.

Arquitectura limpia: la capa agéntica depende de `LLMProvider`. `FallbackLLM`
proporciona una respuesta determinista y fundamentada en el contexto recuperado
(para desarrollo/tests), `OllamaLLM` llama a un servidor Ollama y `OpenAILLM`
consume la API de Chat Completions de OpenAI (o cualquier endpoint compatible).
"""

from __future__ import annotations

import asyncio
import json
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import lru_cache

import httpx


class LLMProvider(ABC):
    """Contrato para la generación de respuestas del LLM."""

    @abstractmethod
    async def generate(self, prompt: str, context: list[str] | None = None) -> str:
        """Genera una respuesta completa a partir del prompt y el contexto."""

    @abstractmethod
    async def stream(self, prompt: str, context: list[str] | None = None) -> AsyncIterator[str]:
        """Genera la respuesta como un flujo de fragmentos de texto."""


class FallbackLLM(LLMProvider):
    """LLM determinista que fundamenta su respuesta en el contexto recuperado."""

    async def generate(self, prompt: str, context: list[str] | None = None) -> str:
        ctx = context or []
        if ctx:
            return f"Respuesta basada en el contexto recuperado: {ctx[0]}"
        return "No se encontró información relevante en el contexto."

    async def stream(self, prompt: str, context: list[str] | None = None) -> AsyncIterator[str]:
        answer = await self.generate(prompt, context)
        for token in answer.split(" "):
            yield token + " "
            await asyncio.sleep(0)


class OllamaLLM(LLMProvider):
    """Cliente de Ollama (API HTTP local), para generación y streaming.

    Soporta autenticación opcional mediante `api_key` (Bearer token) para
    servidores privados que la exijan, y un `http_client` inyectable para tests
    (p. ej. ``httpx.MockTransport``).
    """

    def __init__(
        self,
        base_url: str,
        model: str,
        api_key: str | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._api_key = api_key
        # Cliente inyectable para tests (p. ej. httpx.MockTransport).
        self._http_client = http_client

    @asynccontextmanager
    async def _session(self) -> AsyncIterator[httpx.AsyncClient]:
        """Devuelve el cliente inyectado o crea uno por llamada."""
        if self._http_client is not None:
            yield self._http_client
        else:
            async with httpx.AsyncClient(timeout=120.0) as client:
                yield client

    def _headers(self) -> dict[str, str]:
        """Cabeceras HTTP; añade Bearer token cuando hay `api_key`."""
        if self._api_key:
            return {"Authorization": f"Bearer {self._api_key}"}
        return {}

    async def generate(self, prompt: str, context: list[str] | None = None) -> str:
        async with self._session() as client:
            response = await client.post(
                f"{self._base_url}/api/generate",
                json={"model": self._model, "prompt": prompt, "stream": False},
                headers=self._headers(),
            )
            response.raise_for_status()
            return response.json().get("response", "")

    async def stream(self, prompt: str, context: list[str] | None = None) -> AsyncIterator[str]:
        async with self._session() as client:
            async with client.stream(
                "POST",
                f"{self._base_url}/api/generate",
                json={"model": self._model, "prompt": prompt, "stream": True},
                headers=self._headers(),
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    data = json.loads(line)
                    if data.get("response"):
                        yield data["response"]


class OpenAILLM(LLMProvider):
    """Cliente de Chat Completions de OpenAI (o endpoints OpenAI-compatibles).

    Habla la API ``/v1/chat/completions`` usando httpx de forma asíncrona y con
    soporte de streaming SSE. El `api_key` se lee de ``OPENAI_API_KEY`` y el
    endpoint por defecto es ``https://api.openai.com/v1``. Se puede sobrescribir
    con ``openai_base_url`` para usar gateways u Ollama con API compatible.
    """

    _DEFAULT_BASE_URL = "https://api.openai.com/v1"

    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._model = model
        self._base_url = (base_url or self._DEFAULT_BASE_URL).rstrip("/")
        # Cliente inyectable para tests (p. ej. httpx.MockTransport).
        self._http_client = http_client

    @asynccontextmanager
    async def _session(self) -> AsyncIterator[httpx.AsyncClient]:
        """Devuelve el cliente inyectado o crea uno por llamada."""
        if self._http_client is not None:
            yield self._http_client
        else:
            async with httpx.AsyncClient(timeout=120.0) as client:
                yield client

    def _messages(self, prompt: str, context: list[str] | None) -> list[dict]:
        content = prompt
        if context:
            block = "\n\n---\n\n".join(f"- {chunk}" for chunk in context)
            content = f"Contexto recuperado:\n{block}\n\nPregunta: {prompt}"
        return [
            {"role": "system", "content": "Responde de forma fundamentada y concisa."},
            {"role": "user", "content": content},
        ]

    async def generate(self, prompt: str, context: list[str] | None = None) -> str:
        payload = {
            "model": self._model,
            "messages": self._messages(prompt, context),
            "stream": False,
        }
        headers = {"Authorization": f"Bearer {self._api_key}"}
        async with self._session() as client:
            response = await client.post(
                f"{self._base_url}/chat/completions",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    async def stream(self, prompt: str, context: list[str] | None = None) -> AsyncIterator[str]:
        payload = {
            "model": self._model,
            "messages": self._messages(prompt, context),
            "stream": True,
        }
        headers = {"Authorization": f"Bearer {self._api_key}"}
        async with self._session() as client:
            async with client.stream(
                "POST",
                f"{self._base_url}/chat/completions",
                json=payload,
                headers=headers,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    if line.startswith("data:"):
                        data_str = line[len("data:") :].strip()
                    elif line.startswith("["):
                        data_str = line.strip()
                    else:
                        continue
                    if data_str == "[DONE]":
                        break
                    try:
                        data = json.loads(data_str)
                    except json.JSONDecodeError:
                        continue
                    delta = data.get("choices", [{}])[0].get("delta", {}).get("content")
                    if delta:
                        yield delta


@lru_cache
def get_llm_provider() -> LLMProvider:
    """Fábrica del proveedor de LLM según la configuración (LLM Factory)."""
    from app.agent.llm_factory import LLMFactory

    return LLMFactory().create()
