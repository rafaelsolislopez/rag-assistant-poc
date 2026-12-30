"""Configuración central de la aplicación basada en pydantic-settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import APP_VERSION, DEFAULT_MAX_RETRIES, DEFAULT_TOP_K


class Settings(BaseSettings):
    """Ajustes de la aplicación cargados desde variables de entorno / archivo .env.

    Convenciones de nomenclatura:
    - Las variables de entorno se expresan en UPPER_SNAKE_CASE y pydantic-settings
      las mapea automáticamente a los campos (case_sensitive=False).
    - Campos con prefijo opcional `RAG_` pueden coexistir sin colisión.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    environment: str = "local"
    project_name: str = "RAG Assistant PoC"
    app_version: str = APP_VERSION
    log_level: str = "INFO"
    port: int = 8000

    # --- Vector store (Fase 5) ---
    vector_store_backend: str = "memory"  # "memory" | "chroma"
    chroma_host: str = "chromadb"
    chroma_port: int = 8000
    collection_name: str = "documents"

    # --- Embeddings (Fase 5) ---
    embedding_backend: str = "hash"  # "hash" | "sentence_transformer"
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dim: int = 256

    # --- LLM (Fase 5/6) ---
    # Backend del proveedor de LLM: "fallback" | "ollama" | "openai" | "deepseek".
    # - "fallback" : respuestas deterministas (dev/tests, sin servicios externos).
    # - "ollama"   : servidor Ollama local/remoto (LLM_BASE_URL y opcional LLM_API_KEY).
    # - "openai"   : proveedor Cloud OpenAI-compatible (OPENAI_API_KEY o LLM_API_KEY).
    # - "deepseek" : proveedor Cloud DeepSeek (DEEPSEEK_API_KEY o LLM_API_KEY).
    llm_backend: str = "fallback"
    llm_model: str = "llama3.2"

    # Base URL compartida del LLM (Ollama en VM, gateways, etc.).
    # Si se define, tiene prioridad sobre los valores específicos por proveedor.
    llm_base_url: str | None = None
    # API Key compartida (alternativa a OPENAI_API_KEY / DEEPSEEK_API_KEY).
    llm_api_key: str | None = None

    # --- Ollama ---
    ollama_base_url: str = "http://ollama:11434"
    # API Key opcional para Ollama (Bearer token cuando el servidor requiere auth).
    ollama_api_key: str | None = None  # OLLAMA_API_KEY

    # --- LLM Cloud: OpenAI (y endpoints compatibles) ---
    openai_api_key: str | None = None  # OPENAI_API_KEY
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str | None = None

    # --- LLM Cloud: DeepSeek (API compatible con Chat Completions) ---
    deepseek_api_key: str | None = None  # DEEPSEEK_API_KEY
    deepseek_model: str = "deepseek-chat"
    deepseek_base_url: str = "https://api.deepseek.com/v1"

    # --- Recuperación y orquestación ---
    retriever_top_k: int = DEFAULT_TOP_K
    max_retries: int = DEFAULT_MAX_RETRIES


@lru_cache
def get_settings() -> Settings:
    """Devuelve una instancia única (cacheada) de la configuración."""
    return Settings()
