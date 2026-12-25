"""LLM Factory híbrida: proveedor Cloud (OpenAI) u Ollama según `.env`.

Permite alternar el backend del modelo de lenguaje sin tocar el código de la
capa agéntica:

- ``LLM_BACKEND=openai``  → ``OpenAILLM`` (requiere ``OPENAI_API_KEY``).
- ``LLM_BACKEND=ollama``  → ``OllamaLLM`` (usa ``OLLAMA_BASE_URL``).
- ``LLM_BACKEND=fallback``→ ``FallbackLLM`` (determinista, dev/tests).

Expone ``LLMFactory`` (inyectable) y la función singleton ``build_llm_provider``.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from app.agent.llm import FallbackLLM, LLMProvider, OllamaLLM, OpenAILLM
from app.core.config import Settings, get_settings

_BACKENDS = ("fallback", "ollama", "openai")


class LLMFactory:
    """Fábrica híbrida de proveedores de LLM según la configuración."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def create(self) -> LLMProvider:
        """Devuelve el proveedor configurado en ``llm_backend``."""
        backend = (self._settings.llm_backend or "fallback").lower()
        if backend == "ollama":
            return OllamaLLM(
                base_url=self._settings.ollama_base_url,
                model=self._settings.llm_model,
            )
        if backend == "openai":
            if not self._settings.openai_api_key:
                raise ValueError(
                    "OPENAI_API_KEY no configurado. Establece LLM_BACKEND=openai junto a "
                    "la variable OPENAI_API_KEY (y opcionalmente OPENAI_BASE_URL)."
                )
            return OpenAILLM(
                api_key=self._settings.openai_api_key,
                model=self._settings.openai_model,
                base_url=self._settings.openai_base_url,
            )
        if backend == "fallback":
            return FallbackLLM()
        raise ValueError(
            f"LLM_BACKEND desconocido '{backend}'. Válidos: {', '.join(_BACKENDS)}."
        )

    def describe(self) -> dict[str, Any]:
        """Devuelve un descriptor del backend activo (para observabilidad)."""
        backend = (self._settings.llm_backend or "fallback").lower()
        desc: dict[str, Any] = {"backend": backend}
        if backend == "ollama":
            desc["model"] = self._settings.llm_model
            desc["base_url"] = self._settings.ollama_base_url
        if backend == "openai":
            desc["model"] = self._settings.openai_model
            desc["base_url"] = self._settings.openai_base_url or OpenAILLM._DEFAULT_BASE_URL
        return desc


@lru_cache
def build_llm_provider() -> LLMProvider:
    """Fábrica singleton que usa la configuración global (cached)."""
    return LLMFactory().create()


def get_llm_factory() -> LLMFactory:
    """Devuelve una instancia de la fábrica con la configuración global."""
    return LLMFactory()