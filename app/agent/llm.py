"""Proveedores de LLM: abstracción e implementaciones.

Arquitectura limpia: la capa agéntica depende de `LLMProvider`. `FallbackLLM`
proporciona una respuesta determinista y fundamentada en el contexto recuperado
(para desarrollo/tests), mientras que `OllamaLLM` llama a un servidor Ollama.
"""

from __future__ import annotations

import asyncio
import json
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from functools import lru_cache

from app.core.config import get_settings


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
    """Cliente de Ollama (API HTTP local), para generación y streaming."""

    def __init__(self, base_url: str, model: str) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model

    async def generate(self, prompt: str, context: list[str] | None = None) -> str:
        import httpx

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self._base_url}/api/generate",
                json={"model": self._model, "prompt": prompt, "stream": False},
            )
            response.raise_for_status()
            return response.json().get("response", "")

    async def stream(self, prompt: str, context: list[str] | None = None) -> AsyncIterator[str]:
        import httpx

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{self._base_url}/api/generate",
                json={"model": self._model, "prompt": prompt, "stream": True},
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    data = json.loads(line)
                    if data.get("response"):
                        yield data["response"]


@lru_cache
def get_llm_provider() -> LLMProvider:
    """Fábrica del proveedor de LLM según la configuración."""
    settings = get_settings()
    if settings.llm_backend == "ollama":
        return OllamaLLM(base_url=settings.ollama_base_url, model=settings.llm_model)
    return FallbackLLM()
