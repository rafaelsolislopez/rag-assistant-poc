"""Constantes y estándares de nomenclatura del proyecto.

Concentra los identificadores estables (nombres de variables de entorno,
versiones, rutas e intenciones del router) para evitar valores mágicos
dispersos en el código.
"""

# --- Identidad y versionado ---
APP_NAME = "RAG Assistant PoC"
APP_VERSION = "1.0.0"

# --- Convenciones de nomenclatura de variables de entorno ---
# Las variables se expresan en UPPER_SNAKE_CASE y, cuando corresponda,
# prefijadas con RAG_ para evitar colisiones con el entorno.
ENV_PREFIX = "RAG_"
ENV_SEPARATOR = "_"

# --- Rutas relevantes del proyecto ---
CHANGELOG_FILE = "CHANGELOGS.md"
PROMPTS_FILE = "prompts.yaml"
DOCS_COLLECTION = "documents"

# --- Intenciones del router agéntico ---
INTENT_RAG_SEARCH = "RAG_SEARCH"
INTENT_DOCUMENTATION = "DOCUMENTATION"
INTENT_DATA_ANALYSIS = "DATA_ANALYSIS"
INTENT_SECURITY = "SECURITY"
# Alias retrocompatible de la intención de seguridad.
INTENT_SECURITY_CHECK = INTENT_SECURITY
INTENT_GENERAL_CHAT = "GENERAL_CHAT"

# --- Retries ---
DEFAULT_MAX_RETRIES = 2
DEFAULT_TOP_K = 4
