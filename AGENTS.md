# AGENTS — Directrices de desarrollo

Convenciones de arquitectura y desarrollo del proyecto `rag-assistant-poc`.

## Convenciones generales

- **Python 3.12** con tipado estricto y `async def` para operaciones de I/O.
- **Arquitectura limpia**: separación entre la capa de configuración (`app/core`), la capa de interfaz (`app/api`) y la capa de runtime/dominio (`app/agent`).
- **TDD**: todo cambio funcional debe ir acompañado de sus tests (`tests/`) y mantener el 100% de la suite en verde.
- **Dependencias explícitas** en `requirements.txt`; configuración vía variables de entorno / `.env` con `pydantic-settings`.

## Arquitectura interna del módulo agéntico (`app/agent/`)

La capa agéntica de runtime implementa el agente RAG. Estructura y responsabilidades:

| Componente | Responsabilidad |
|---|---|
| `harness.py` | **Arnés de ejecución**: valida la entrada, enruta por intención (Router), orquesta los agentes con bucle ReAct (`trace`), política de reintentos y fallback, trazabilidad de tokens y valida la salida. |
| `agents/` | **Multi-agente**: `router_agent.py` (clasifica intención: `RAG_SEARCH`, `DOCUMENTATION`, `DATA_ANALYSIS`/`DATA_QUERY`, `SECURITY`/`SECURITY_CHECK`/`SECURITY_AUDIT`, `GENERAL_CHAT`; con prioridad **fail-closed** para seguridad), `rag_agent.py` (búsqueda/síntesis), `doc_agent.py` (documentación) y `guard_agent.py` (validación entrada/salida y anti-prompt-injection). |
| `tools/` | **Herramientas ejecutables** invocables por el agente (búsqueda vectorial, carga/fragmentación, embeddings, vector store), registradas mediante el decorador `@tool`. |
| `rails/` | **Guardarraíles**: de entrada (`input_rails.py`, sanitización y anti-prompt-injection) y de salida (`output_rails.py`, validación de respuestas). |
| `prompts/` | **System Prompts estructurados** en `prompts.yaml` (`role`, `description`, `instructions`, `constraints`, `output_format` JSON Schema, `examples`), cargados y validados por `loader.py` (Pydantic v2, singleton, inyección de variables en runtime). |
| `mcp/` | **Clientes y configuración** para herramientas estandarizadas MCP (Model Context Protocol). |
| `skills/` | **Habilidades complejas** (`BaseSkill`): ingesta de documentos (`ingestion_skill.py`) y documentación técnica y gobernanza (`documentation_skill.py`, incluido el `governance_manual` con matriz anti-Prompt Injection). |
| `llm_factory.py` | **LLM Factory híbrida**: alterna entre `fallback`, `ollama`, `openai` y `deepseek` desde `.env` (`LLM_BASE_URL` / `LLM_API_KEY` / `OLLAMA_API_KEY` / claves específicas). |
| `token_usage.py` | **Trazabilidad de tokens**: estima el consumo (prompt/completado/total) por petición para auditoría y control de costes. |
| `schemas/` (dominio) | **DTO estándar**: `IncomingMessageDTO` + `MessageChannel` para desacoplar el origen del mensaje (WhatsApp, Telegram, Web, n8n). |

Flujo de ejecución: `AgentHarness.run()` → validación de entrada (`rails`) → clasificación de intención (`router_agent`, fail-closed) → enrutado al agente especializado (RAG / Documentación / Seguridad / Análisis) → inyección de contexto en `SYSTEM_RAG_PROMPT` (`prompts/`) → LLM con reintentos → validación de salida (`rails`) → respuesta (JSON o streaming SSE).

## Estándares y utilidades en `app/core/`

- `constants.py` — identificadores estables: versionado (`APP_VERSION`), rutas y convención `UPPER_SNAKE_CASE` para variables de entorno.
- `config.py` — `Settings` (pydantic-settings) con los backends de vector store, embeddings, LLM, retries y top-k.
- `changelog.py` — `ChangelogManager` para registrar automáticamente hitos/versiones en `CHANGELOGS.md`.
- `logging.py` — logging estructurado con `structlog` (emisión JSON).

## Estructura de tests

- `tests/unit/` — tests rápidos marcados `@pytest.mark.unit`.
- `tests/integration/` — flujos completos marcados `@pytest.mark.integration`, incluido `test_full_pipeline.py`.

Ejecución: `pytest -v` (completa), `pytest -m unit` o `pytest -m integration`.

## Releases y CI/CD

- `scripts/release.sh` — helper de release: `patch`/`minor`/`major` **o versión explícita**
  (`./scripts/release.sh v1.0.0`), actualiza `APP_VERSION` (en `constants.py` y `.env.example`),
  `CHANGELOGS.md`, `STATUS_APP.md` y crea el tag `git tag vX.Y.Z`.
- `.github/workflows/ci.yml` — validación en cada push/PR: `ruff check .`, `pytest` y `docker build`.
- `.github/workflows/release.yml` — al publicar un tag `v*`: valida tests, extrae
  las notas del changelog y publica el Release en GitHub, además de construir la imagen Docker.

## Frontend (Streamlit)

Aplicación independiente en `frontend/` (no importada por la API) que consume la
API vía HTTP sobre el puerto 8501. Proporciona tres paneles:

- **Chat** — streaming SSE contra `/api/v1/query` (`stream=true`).
- **Subida de documentos** — `POST /api/v1/documents/ingest`.
- **Documentación técnica** — `GET /api/v1/documentation/{kind}` generada por el `DocumentationSkill`.

La URL de la API se configura con la variable de entorno `API_URL`
(por defecto `http://api:8000` dentro de la red de Docker).
