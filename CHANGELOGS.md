# Changelog

> Registro de cambios y estado del proyecto `rag-assistant-poc`.
> Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [Versionado Semántico](https://semver.org/lang/es/).
> Fichero único: unifica el histórico de cambios (lo ya hecho), el estado y el backlog de pendientes.

## [Unreleased] — 2026-12-30

### Iteración TDD & KISS — Suite reestructurada, cobertura y release explícito

**Estado:** código completado ✅ · suite local **126 passed** (1 skipped ChromaDB→contenedor) ✅ · cobertura **91%** sobre `app/` ✅ · `ruff check .` limpio ✅.

#### Tests (TDD)
- `tests/unit/test_prompts_yaml.py` — contrato de `prompts.yaml` (secciones obligatorias, JSON Schema 2020-12, enum del router con aliases, singleton del loader, inyección de variables).
- `tests/unit/test_router_agent.py` — clasificación de intenciones (incl. aliases `DATA_QUERY`/`SECURITY_AUDIT` y prioridad fail-closed) + delegación del `AgentHarness` a RAG/Doc/Security/Análisis vía ReAct trace.
- `tests/unit/test_agents.py` — reducido a los agentes especializados (RAG/Doc) sin duplicación (KISS).
- `tests/unit/test_llm_factory.py` — nuevo test de contrato `LLMProvider` para todos los backends (fallback/ollama/openai/deepseek).
- `tests/integration/test_rag_pipeline.py` — ranking semántico (documento relevante primero) + test específico **ChromaDB end-to-end** que se activa dentro del contenedor (`VECTOR_STORE_BACKEND=chroma`).
- Eliminado `test_prompts.py` (supersedido por `test_prompts_yaml.py`).

#### Operativa (KISS)
- `scripts/release.sh` — acepta **versión explícita** (`./scripts/release.sh v1.0.0` o `1.0.0`) además de `patch|minor|major`; sincroniza `APP_VERSION`, `CHANGELOGS.md`, `STATUS_APP.md` y crea el tag `vX.Y.Z`.

#### Documentación
- `README.md` — quick start con `docker-compose up -d --build` (y legacy), tabla completa de variables `.env` y contadores actualizados.
- `AGENTS.md` — flujo final del RouterAgent (aliases + fail-closed), estructura de `prompts.yaml` (`role`, `description`, `instructions`, `constraints`, `output_format`, `examples`) y `release.sh` con versión explícita.
- `STATUS_APP.md` — métricas de cobertura (91%) y series de verificación.

---

### Complementos v1.0.0 — Entorno demo + OLLAMA_API_KEY + intenciones normativas

**Estado:** código completado ✅ · suite local **122 passed** ✅ · `ruff check .` limpio ✅ · YAML de compose válido ✅.

#### Entorno de demostración comercial (PYMEs)
- `docker-compose.demo.yml` — stack demo autocontenido: `postgres` (16-alpine, stock/pedidos/facturas) y `mongo` (7) sembrados con datos dummy, más `api` y `frontend` para la demo completa.
- `scripts/init.sql` — seed SQL de PostgreSQL: esquema (`stock`, `pedidos`, `facturas`) + 10 registros por tabla con datos realistas de PYME.
- `scripts/init-mongo.js` — seed equivalente de MongoDB (colecciones `stock`, `pedidos`, `facturas`).

#### LLM Factory — Ollama con autenticación
- `app/core/config.py` y `.env.example` — nueva variable `OLLAMA_API_KEY` (Bearer token opcional para servidores Ollama privados).
- `app/agent/llm.py` — `OllamaLLM` admite `api_key` (cabecera `Authorization: Bearer`) y `http_client` inyectable para tests.
- `app/agent/llm_factory.py` — la fábrica prioriza `LLM_API_KEY` compartida sobre `OLLAMA_API_KEY`; `describe()` informa del modo de auth (`bearer`/`none`).

#### Enrutado agéntico — intenciones normativas v1.0
- `app/core/constants.py` y `app/agent/agents/router_agent.py` — aliases `SECURITY_AUDIT` (→ `SECURITY`) y `DATA_QUERY` (→ `DATA_ANALYSIS`) + keywords de clasificación ("auditoría de seguridad", "data query", "consulta de datos", …).
- `router_agent.py` — prioridad **fail-closed**: la detección de seguridad antecede a la documentación.
- `app/agent/prompts/prompts.yaml` — `output_format` del router ampliado con `SECURITY_AUDIT` y `DATA_QUERY`.

#### Tests (TDD)
- 7 tests nuevos: aliases y keywords del router, `OLLAMA_API_KEY` (específica y compartida), `describe().auth` y cabecera Bearer de `OllamaLLM`. **Suite: 122 passed.**

#### Infraestructura — Activación del motor Docker (WSL2)
- Diagnóstico y resolución del bloqueo del motor Docker en la máquina de desarrollo (ver `STATUS_APP.md` §6).
- `VirtualMachinePlatform` habilitada tras el 1er reinicio (`HypervisorPresent=True`, Docker Desktop ya arranca).
- **Causa raíz identificada**: `Microsoft-Windows-Subsystem-Linux` y `HypervisorPlatform` deshabilitadas → WSL2 (backend `docker-desktop`) no podía iniciar y el daemon quedaba colgado.
- Script elevado `wsl-feature-fix.ps1` lanzado para habilitar ambas características + `wsl --install --no-distribution` → **pendiente del 2º reinicio** para la verificación en contenedor (`docker compose exec api pytest -v` y validación del entorno demo).

---

## [1.0.0] — 2026-12-24

### Versión 1.0.0 — Production-Ready (6 fases)

**Estado:** código completado ✅ · suite local **115 passed** ✅ · `ruff check .` limpio ✅ · `docker compose config` válido ✅.

#### Fase 1 — Prompts YAML + LLM Factory híbrida
- `app/agent/prompts/prompts.yaml` — prompts estructurados con `role`, `description`, `instructions`, `constraints`, `output_format` (JSON Schema 2020-12) y `examples` para todos los roles (`system_rag`, `router`, `documentation`, `rag_agent`, `data_analysis`, `security`, `guard`).
- `app/agent/prompts/loader.py` — cargador Pydantic v2 singleton con inyección de variables en runtime (`render_system_prompt(name, **variables)`).
- `app/agent/llm_factory.py` — `LLMFactory` híbrida: `fallback`, `ollama`, `openai`, `deepseek` desde `.env` (`LLM_BASE_URL` / `LLM_API_KEY` / claves específicas).
- `app/agent/llm.py` — nuevo proveedor `OpenAILLM` (Chat Completions vía httpx, streaming SSE, cliente inyectable para tests).

#### Fase 2 — Orquestación multi-agente
- `router_agent.py` — intención `SECURITY` (alias retrocompatible `SECURITY_CHECK`) y categorías `RAG_SEARCH`, `DOCUMENTATION`, `DATA_ANALYSIS`, `GENERAL_CHAT`.
- `rag_agent.py` — síntesis RAG basada en evidencia + trazabilidad de tokens (`usage`).
- `doc_agent.py` — detección del `kind` de documento solicitado (diagramas, manuales, gobernanza).
- `guard_agent.py` — guardarraíles de entrada/salida y anti-Prompt Injection.
- `harness.py` — flujo ReAct guiado por `RouterAgent` con `_route`, `_trace` y `_guard_agent_report`.

#### Fase 3 — Pipeline RAG + DTO estándar
- `docker-compose.yml` — servicio `chromadb` (puerto 8000) y `frontend` (8501).
- `requirements.txt` — `chromadb`, `sentence-transformers`, `langchain-text-splitters`.
- `document_loader.py`, `ingestion_skill.py`, `retriever_tool.py` — chunking ~500/overlap 50, embeddings, búsqueda top-K.
- `app/schemas/message.py` — `IncomingMessageDTO` y `MessageChannel` (WhatsApp, Telegram, Web, n8n, API) para desacoplar el origen del mensaje.
- `POST /api/v1/documents/ingest` — endpoint de ingesta.
- `app/agent/token_usage.py` — estimación y trazabilidad de tokens por petición.

#### Fase 4 — Documentación técnica y gobernanza
- `documentation_skill.py` — diagramas Mermaid (`classDiagram`, `sequenceDiagram`), manual de usuario, manual de arquitectura y nuevo `governance_manual` con matriz anti-Prompt Injection, sanitización en `rails/` y control de costes de tokens.
- `output_rails.py` — validación estructural de `sources`.

#### Fase 5 — Streaming, Streamlit y releases
- `app/api/v1/query.py` — `StreamingResponse` SSE cuando `stream=True` (eventos `sources`, `delta`, `usage`, `done`).
- `frontend/main.py` — chat RAG con streaming e historial en `session_state`, subida de documentos y visor Mermaid renderizado (HTML/components).
- `scripts/release.sh` — bump SemVer + actualización de `CHANGELOGS.md` y `STATUS_APP.md` + tag git.

#### Fase 6 — Pruebas integrales (TDD)
- `tests/integration/test_full_pipeline.py` — suite completa end-to-end.
- Nuevos unit: `test_llm_factory.py`, `test_config.py`, `test_schemas.py`, `test_token_usage.py`; ampliados `test_prompts.py`, `test_agents.py`, `test_documentation_skill.py`.
- `app/main.py` — `version=settings.app_version` (1.0.0).

#### Documentación de arquitectura
- `ARCHITECTURE.md` — documento de referencia legible por IA: diagrama de arquitectura y de clases (Mermaid), catálogo de funciones (entrada/salida/acciones/tests), estado funcional por componente, puntos no funcionales, configuración `.env`, comandos y roadmap de mejoras.

---

## [Unreleased] — 2026-12-24

### Versión 0.2.0 — Estándares, Multi-Agente y Prompts YAML

**Estado:** código completado ✅ · suite local **62 passed** ✅ · `ruff check .` limpio ✅ · `docker compose config` válido ✅.

- `app/core/constants.py` — estándares de nomenclatura (`UPPER_SNAKE_CASE`), versionado y rutas.
- `app/core/config.py` — `Settings` ampliado (`app_version`, `max_retries`, `top_k`).
- `app/agent/prompts/prompts.yaml` — System Prompts estructurados (`role`, `instructions`, `constraints`, `output_format`, `examples`).
- `app/agent/prompts/loader.py` — gestor singleton que valida el YAML con Pydantic v2.
- `app/agent/agents/` — `router_agent.py`, `rag_agent.py`, `doc_agent.py` (arquitectura multi-agente).
- `app/agent/harness.py` — orquestación por Router + bucle ReAct con reintentos y fallback.
- `app/core/changelog.py` — `ChangelogManager` para registro automático de hitos en `CHANGELOGS.md`.
- Tests reorganizados en `tests/unit/` y nueva suite `tests/integration/test_full_pipeline.py`.

---

## [Unreleased] — 2026-12-24

### Frontend Streamlit + Skill de Documentación Técnica y Gobernanza

**Estado:** código completado ✅ · suite local **49 passed** ✅ · `ruff check .` limpio ✅ · `docker compose config` válido ✅.

- `app/agent/skills/documentation_skill.py` — `DocumentationSkill` que genera manuales y diagramas Mermaid (`classDiagram`, `sequenceDiagram`) y manuales de usuario, arquitectura, testing y seguridad/gobernanza.
- `app/api/v1/documentation.py` — endpoint `GET /api/v1/documentation/{kind}` (+ índice) que expone el skill.
- `app/api/v1/schemas.py` — esquema `DocumentationResponse`.
- `frontend/` — aplicación Streamlit independiente (`main.py`, `requirements.txt`, `Dockerfile`) con paneles de chat (streaming SSE), subida de documentos y documentación técnica.
- `docker-compose.yml` — servicio `frontend` (puerto 8501, `API_URL=http://api:8000`).
- `AGENTS.md` — documentación del módulo `skills/` y de la interfaz Streamlit.
- Tests: `tests/test_documentation_skill.py` y `tests/integration/test_documentation.py`.

---

## [Unreleased] — 2026-12-24

### Fase 5 + 6 — Pipeline RAG real (vector store) + Streaming

**Estado:** código completado ✅ · suite local **40 passed** ✅ · `ruff check .` limpio ✅ · `docker compose config` válido ✅ · ejecución en Docker ⏳ (daemon local pendiente de reinicio WSL2).

- `app/agent/tools/embeddings.py` — abstracción `EmbeddingProvider` + `HashEmbedder` (determinista) + `SentenceTransformerEmbedder` (lazy) + fábrica.
- `app/agent/tools/vector_store.py` — abstracción `VectorStore` + `InMemoryVectorStore` + `ChromaVectorStore` (cliente HTTP lazy) + fábrica.
- `app/agent/tools/document_loader.py` — `load_document` (PDF/TXT/MD) + `chunk_text` (~500 tokens, solape 50).
- `app/agent/llm.py` — abstracción `LLMProvider` + `FallbackLLM` (fundamentado) + `OllamaLLM` (lazy) + fábrica.
- `app/agent/skills/ingestion_skill.py` — habilidad que orquesta carga → fragmentación → embeddings → indexación.
- `app/api/v1/documents.py` — endpoint `POST /documents/ingest` (multipart).
- `app/agent/tools/retriever_tool.py` — búsqueda vectorial real (embedding de la consulta + top-k).
- `app/agent/harness.py` — conecta retriever → inyección en `SYSTEM_RAG_PROMPT` → LLM (con reintentos) → `output_rails`, + variante `run_stream`.
- `app/agent/prompts/rag_prompts.py` — `build_rag_prompt()`.
- `app/api/v1/query.py` — soporte de `stream=True` vía `StreamingResponse` (Server-Sent Events).
- `docker-compose.yml` — servicio `chromadb` (imagen `chromadb/chroma`, puerto 8001→8000, volumen persistente).
- Tests: `tests/test_document_loader.py`, `tests/test_vector_store.py`, `tests/integration/test_rag_pipeline.py`.

> **Arquitectura**: backends reales (ChromaDB, sentence-transformers, Ollama) son opcionales y se activan por configuración; por defecto se usan `InMemoryVectorStore` + `HashEmbedder` + `FallbackLLM`, de modo que la suite es totalmente determinista y no requiere servicios externos.

---

## [Unreleased] — 2026-12-24

### Fase 4 — CI/CD (GitHub Actions) + consolidación Fases 1-3

**Estado:** código completado ✅ · suite local **28 passed** ✅ · `ruff check .` limpio ✅ · verificación en Docker ⏳ (daemon local pendiente de reinicio WSL2, ver *Backlog*).

#### Added
- `.github/workflows/ci.yml` — pipeline en cada push/PR a `main`/`develop`: `ruff check .`, `pytest -v` y `docker build .`.
- `pyproject.toml` — configuración mínima de `ruff` (`line-length=120`, selección `E/F/W`, `E501` ignorado).
- `app/db/base_repository.py` — interfaz abstracta `BaseRepository` (ABC) + excepciones `RepositoryError`, `DuplicateItemError`, `ItemNotFoundError`.
- `app/db/memory_repository.py` — implementación en memoria (`MemoryRepository`) con `create/read/list/update/delete/clear`.
- `app/api/v1/schemas.py` — esquemas Pydantic v2 estrictos (`ItemCreate`, `ItemUpdate`, `ItemResponse`, `QueryRequest`, `QueryResponse`).
- `app/api/v1/greet.py` — endpoint `GET /greet/{name}`.
- `app/api/v1/items.py` — CRUD completo `POST/GET/PUT/DELETE /items` con inyección de dependencias sobre `BaseRepository`.
- `app/api/v1/query.py` — endpoint `POST /query` que enruta a `AgentHarness`.
- `app/agent/skills/__init__.py` y `app/agent/skills/base_skill.py` — contrato `BaseSkill` para habilidades complejas.
- `app/core/logging.py` — configuración de `structlog` (emisión JSON estructurado en stdout).
- `tests/conftest.py` — fixture `client` con `httpx.AsyncClient` (ASGI) + reset del repositorio de `items`.
- Tests: `tests/test_repository.py`, `tests/test_skills.py`, `tests/test_logging.py`, `tests/integration/test_api_endpoints.py`.

#### Changed
- `requirements.txt` — añadidos `ruff` y `pytest-asyncio`.
- `pytest.ini` — `asyncio_mode = auto` y `asyncio_default_fixture_loop_scope = function`.
- `app/main.py` — registrados routers `greet`, `items`, `query` y configuración de logging estructurado.

---

## [Unreleased] — 2026-12-24

### Fase 3 — Tests de integración + Monitorización Prometheus/Grafana

**Estado:** código completado ✅ · verificación end-to-end con Docker **pendiente de reinicio** ⏳

#### Added
- `app/core/memory_store.py` — repositorio CRUD en memoria genérico (`InMemoryStore`) con `create`/`read`/`update`/`delete`/`list` y excepciones `DuplicateItemError` / `ItemNotFoundError`.
- `tests/integration/__init__.py` y `tests/integration/test_full_flow.py` — ciclo de vida completo del CRUD + llamada a `AgentHarness` + endpoints API (`/`, `/api/v1/health`, `/metrics`).
- `pytest.ini` — marcadores `unit` e `integration` registrados (`testpaths = tests`, `addopts = -ra`).
- `config/prometheus.yml` — scrape job `rag-assistant-api` sobre `api:8000/metrics`.

#### Changed
- `app/main.py` — integrado `prometheus-fastapi-instrumentator` exponiendo `/metrics`.
- `docker-compose.yml` — añadidos servicios `prometheus` (puerto 9090) y `grafana` (puerto 3000, admin/admin).
- `tests/test_health.py` y `tests/test_agent.py` — marcados con `pytestmark = pytest.mark.unit`.
- `TODO.md` — eliminado; su contenido (pendientes) se unifica en la sección *Backlog*.

#### Estado de la infraestructura

| Componente | Estado |
|---|---|
| Docker Desktop | ✅ Instalado (CLI v29.10.2 en `%LOCALAPPDATA%\Programs\DockerDesktop\`) |
| WSL2 | ✅ Instalado vía `wsl --install` (sin distribución por defecto) |
| Motor Docker | ⏳ Pendiente de **reiniciar el equipo** para activar WSL2 |
| Test suite local | ✅ **16 passed** (10 unit + 6 integration) |

---

## [0.1.0] — Fase 1 + Fase 2 (ya en `git`, commit `add fastapi`)

### Fase 1 — Inicialización
- FastAPI + config `pydantic-settings`, `Dockerfile` multietapa, `docker-compose.yml` (servicio `api` + healthcheck).

### Fase 2 — Capa agéntica runtime
- `app/agent/` (harness, agents, tools, rails, prompts, mcp) + tests unitarios.

---

## 📋 Backlog (pendientes)

### ⚡ Bloqueante inmediato — Fase 3 (verificación end-to-end con Docker)
1. [ ] **Reiniciar el equipo** (activar WSL2 / Virtual Machine Platform — obligatorio).
2. [ ] `docker compose up --build -d`
3. [ ] `docker compose exec api pytest tests/integration/`
4. [ ] Verificar `http://localhost:8000/metrics`, `http://localhost:9090`, `http://localhost:3000`.

> Si `docker` no aparece en el PATH tras reiniciar, usar:
> `C:\Users\EQUIPO\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe`

### Entorno / Infraestructura
- [ ] Crear `.env` local a partir de `.env.example` (NO versionar).

### Código / Mejoras técnicas
- [ ] Parametrizar el puerto en `Dockerfile` (usar `PORT` de `Settings`).
- [ ] Activar hot-reload (`uvicorn --reload`) en desarrollo.
- [ ] Integrar `structlog` (logging estructurado) en `main.py`.
- [ ] Añadir tests de configuración (`Settings`).

### Fase 2 — Integración real de la capa agéntica
- [ ] Sustituir el placeholder de `harness.py` por la llamada real al LLM + bucle ReAct.
- [ ] Conectar `search_vector_store` con el índice vectorial real.
- [ ] Implementar sanitización completa anti prompt-injection en `input_rails.py`.
- [ ] Validación de salida con esquemas Pydantic en `output_rails.py`.
- [ ] Clientes MCP en `app/agent/mcp/`.
- [ ] Definición de roles del agente en `app/agent/agents/`.

### Gestión del repositorio
- [ ] Commit y push (Fase 1 + 2 + 3): trabajo SIN commitear —
      nuevos `app/core/memory_store.py`, `tests/integration/`, `pytest.ini`, `config/prometheus.yml`, `CHANGELOGS.md`;
      modificados `app/main.py`, `docker-compose.yml`, `tests/test_health.py`, `tests/test_agent.py`; eliminado `TODO.md`.