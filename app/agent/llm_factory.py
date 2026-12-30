"""LLM Factory híbrida: proveedor Cloud (OpenAI/DeepSeek) u Ollama según `.env`.

Permite alternar el backend del modelo de lenguaje sin tocar el código de la
capa agéntica:

- ``LLM_BACKEND=openai``   → ``OpenAILLM`` (usa ``OPENAI_API_KEY`` o ``LLM_API_KEY``).
- ``LLM_BACKEND=deepseek`` → ``OpenAILLM`` contra DeepSeek (``DEEPSEEK_API_KEY`` o ``LLM_API_KEY``).
- ``LLM_BACKEND=ollama``   → ``OllamaLLM`` (``LLM_BASE_URL`` / ``OLLAMA_BASE_URL``,
  con auth opcional vía ``OLLAMA_API_KEY`` o la ``LLM_API_KEY`` compartida).
- ``LLM_BACKEND=fallback`` → ``FallbackLLM`` (determinista, dev/tests).

Expone ``LLMFactory`` (inyectable) y la función singleton ``build_llm_provider``.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from app.agent.llm import FallbackLLM, LLMProvider, OllamaLLM, OpenAILLM
from app.core.config import Settings, get_settings

_BACKENDS = ("fallback", "ollama", "openai", "deepseek")


class LLMFactory:
    """Fábrica híbrida de proveedores de LLM según la configuración."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def _shared_base_url(self, specific: str | None) -> str | None:
        """Prioriza la `LLM_BASE_URL` compartida sobre el valor específico."""
        return self._settings.llm_base_url or specific

    def _shared_api_key(self, specific: str | None) -> str | None:
        """Prioriza la `LLM_API_KEY` compartida sobre la key específica."""
        return self._settings.llm_api_key or specific

    def create(self) -> LLMProvider:
        """Devuelve el proveedor configurado en ``llm_backend``."""
        backend = (self._settings.llm_backend or "fallback").lower()
        if backend == "ollama":
            return OllamaLLM(
                base_url=self._shared_base_url(self._settings.ollama_base_url)
                or self._settings.ollama_base_url,
                model=self._settings.llm_model,
                api_key=self._settings.llm_api_key or self._settings.ollama_api_key,
            )
        if backend == "openai":
            return self._build_openai(
                api_key=self._shared_api_key(self._settings.openai_api_key),
                model=self._settings.openai_model,
                base_url=self._shared_base_url(self._settings.openai_base_url),
                provider="OPENAI_API_KEY",
            )
        if backend == "deepseek":
            return self._build_openai(
                api_key=self._shared_api_key(self._settings.deepseek_api_key),
                model=self._settings.deepseek_model,
                base_url=self._shared_base_url(self._settings.deepseek_base_url)
                or self._settings.deepseek_base_url,
                provider="DEEPSEEK_API_KEY",
            )
        if backend == "fallback":
            return FallbackLLM()
        raise ValueError(
            f"LLM_BACKEND desconocido '{backend}'. Válidos: {', '.join(_BACKENDS)}."
        )

    def _build_openai(
        self,
        *,
        api_key: str | None,
        model: str,
        base_url: str | None,
        provider: str,
    ) -> OpenAILLM:
        """Construye un cliente OpenAI-compatible exigiendo una API key."""
        if not api_key:
            raise ValueError(
                f"Sin API key para '{provider}'. Establece LLM_BACKEND="
                f"{provider.lower().removesuffix('_API_KEY')} junto a {provider} "
                f"o LLM_API_KEY (u OPENAI_API_KEY/DEEPSEEK_API_KEY)."
            )
        return OpenAILLM(api_key=api_key, model=model, base_url=base_url)

    def describe(self) -> dict[str, Any]:
        """Devuelve un descriptor del backend activo (para observabilidad)."""
        backend = (self._settings.llm_backend or "fallback").lower()
        desc: dict[str, Any] = {"backend": backend}
        if backend == "ollama":
            desc["model"] = self._settings.llm_model
            desc["base_url"] = (
                self._shared_base_url(self._settings.ollama_base_url)
                or self._settings.ollama_base_url
            )
            desc["auth"] = "bearer" if (self._settings.llm_api_key or self._settings.ollama_api_key) else "none"
        if backend == "openai":
            desc["model"] = self._settings.openai_model
            desc["base_url"] = self._shared_base_url(self._settings.openai_base_url)
        if backend == "deepseek":
            desc["model"] = self._settings.deepseek_model
            desc["base_url"] = (
                self._shared_base_url(self._settings.deepseek_base_url)
                or self._settings.deepseek_base_url
            )
        return desc


@lru_cache
def build_llm_provider() -> LLMProvider:
    """Fábrica singleton que usa la configuración global (cached)."""
    return LLMFactory().create()


def get_llm_factory() -> LLMFactory:
    """Devuelve una instancia de la fábrica con la configuración global."""
    return LLMFactory()
