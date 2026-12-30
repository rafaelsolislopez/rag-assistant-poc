# STATUS_APP — Estado del proyecto `rag-assistant-poc`

> **Versión:** `1.0.0` (`v1.0.0`) · Revisión funcional del repositorio a fecha de hoy.
> Incluye qué hay implementado,
> qué está pendiente y si funciona (con su estado de tests).
>
> **Convención de estados**
>
> - ✅ **Funciona** — implementado y con tests en verde.
> - ⚠️ **Funciona en local / no verificado** — implementado con backend por defecto o pendiente de validar en el contenedor.
> - 🟡 **Parcial / placeholder** — hay estructura pero falta funcionalidad real.
> - ❌ **No implementado** — solo esqueleto.

---

## 1. Resumen de verificación

| Comprobación | Resultado | Fecha |
|---|---|---|
| `pytest -v` (suite completa) | ✅ **126 passed** + 1 skipped (test ChromaDB → se activa en contenedor con `VECTOR_STORE_BACKEND=chroma`) | hoy |
| `pytest -m unit` | ✅ (unit) | hoy |
| `pytest -m integration` | ✅ (integration) | hoy |
| `ruff check .` | ✅ **All checks passed!** | hoy |
| **Cobertura** (`coverage run --source=app -m pytest`) | ✅ **91%** — 1134 stmts / 105 miss / TOTAL | hoy |
| YAML de compose (`docker-compose.yml` + `docker-compose.demo.yml`) | ✅ parseo válido (pyyaml) | hoy |
| `pytest -v` **en contenedor** (`docker-compose exec api pytest -v`) | ⏳ **Pendiente** — motor Docker en activación (ver sección 6). La suite se validó localmente (Python 3.12.10). | — |

> Nota: los tests se ejecutaron **localmente** (Python 3.12.10, `.venv`). La
> ejecución dentro del contenedor queda **pendiente** hasta activar el motor Docker.

---

## 2. Mapa de módulos y su estado

### Capa de configuración / core (`app/core/`)

| Módulo | Estado | ¿Funciona? | Tests |
|---|---|---|---|
| `config.py` — `Settings` (pydantic-settings v2) | ✅ | ✅ Sí | 🟡 sin test dedicado |
| `constants.py` — estándares de nomenclatura, versionado, intenciones | ✅ | ✅ Sí | ✅ |
| `logging.py` — structlog JSON | ✅ | ✅ Sí | ✅ `test_logging` |
| `changelog.py` — `ChangelogManager` (registro automático en `CHANGELOGS.md`) | ✅ | ✅ Sí | ✅ `test_changelog` |
| `memory_store.py` — store CRUD (legacy) | ✅ | ✅ Sí | ✅ |

### Capa de persistencia (`app/db/`)

| Módulo | Estado | ¿Funciona? | Tests |
|---|---|---|---|
| `base_repository.py` — `BaseRepository` (ABC) + excepciones | ✅ | ✅ Sí | ✅ `test_repository` |
| `memory_repository.py` — `MemoryRepository` | ✅ | ✅ Sí | ✅ |

### Capa de interfaz HTTP (`app/api/v1/`)

| Endpoint | Estado | ¿Funciona? | Tests |
|---|---|---|---|
| `GET /api/v1/health` | ✅ | ✅ Sí | ✅ `test_health` |
| `GET /api/v1/greet/{name}` | ✅ | ✅ Sí | ✅ |
| `/api/v1/items` (CRUD completo) | ✅ | ✅ Sí | ✅ |
| `POST /api/v1/query` (JSON) | ✅ | ✅ Sí | ✅ |
| `POST /api/v1/query` (SSE `stream=true`) | ✅ | ✅ Sí | ✅ |
| `POST /api/v1/documents/ingest` (multipart) | ✅ | ✅ Sí | ✅ |
| `GET /api/v1/documentation` y `/api/v1/documentation/{kind}` | ✅ | ✅ Sí | ✅ |
| `GET /metrics` (Prometheus) | ✅ | ✅ Sí | ✅ |

### Capa agéntica (`app/agent/`)

| Componente | Estado | ¿Funciona? | Tests |
|---|---|---|---|
| `harness.py` — orquestación Router + ReAct + guard + reintentos | ✅ | ✅ Sí | ✅ `test_agent`, `test_full_flow` |
| `agents/router_agent.py` — intenciones (RAG_SEARCH, DOCUMENTATION, DATA_ANALYSIS/DATA_QUERY, SECURITY/SECURITY_CHECK/SECURITY_AUDIT, GENERAL_CHAT) | ✅ | ✅ Sí | ✅ `test_agents` |
| `agents/rag_agent.py` — búsqueda/síntesis RAG | ✅ | ✅ Sí | ✅ |
| `agents/doc_agent.py` — documentación | ✅ | ✅ Sí | ✅ |
| `agents/guard_agent.py` — validación entrada/salida + anti-prompt-injection | ✅ | ✅ Sí | ✅ `test_guard` |
| `tools/document_loader.py` — chunking PDF/TXT/MD (~500 tokens, overlap 50) | ✅ | ✅ Sí (TXT/MD; PDF perezoso) | ✅ `test_document_loader` |
| `tools/embeddings.py` — `EmbeddingProvider` (Hash / sentence-transformers) | ✅ | ✅ (Hash por defecto) | 🟡 sin test directo |
| `tools/vector_store.py` — `VectorStore` (Memory / Chroma) | ✅ | ✅ (Memory por defecto) | ✅ `test_vector_store` |
| `tools/retriever_tool.py` — búsqueda vectorial top-K | ✅ | ✅ | ✅ |
| `skills/ingestion_skill.py` — carga→chunking→embeddings→indexado | ✅ | ✅ | ✅ (vía integración) |
| `skills/documentation_skill.py` — Mermaid + manuales | ✅ | ✅ | ✅ `test_documentation_skill` |
| `rails/input_rails.py` — sanitización + `has_prompt_injection` | ✅ | ✅ | ✅ `test_guard` |
| `rails/output_rails.py` — validación de salida | ✅ | ✅ | ✅ `test_agent` |
| `prompts/prompts.yaml` — prompts estructurados (JSON Schema + variables) | ✅ | ✅ | ✅ `test_prompts` |
| `prompts/loader.py` — loader Pydantic v2 (singleton, inyección de variables) | ✅ | ✅ | ✅ `test_prompts` |
| `prompts/rag_prompts.py` — `SYSTEM_RAG_PROMPT` + `build_rag_prompt` | ✅ | ✅ | ✅ |
| `mcp/` | 🟡 | ❌ | ❌ |
| `llm.py` — `LLMProvider` (Fallback / Ollama / OpenAI) | ✅ | ✅ (Fallback por defecto) | ✅ `test_llm_factory` |
| `llm_factory.py` — `LLMFactory` híbrida (fallback/ollama/openai/deepseek, `OLLAMA_API_KEY` opcional) | ✅ | ✅ | ✅ `test_llm_factory` |
| `token_usage.py` — trazabilidad de tokens por petición | ✅ | ✅ | ✅ `test_token_usage` |
| `schemas/message.py` — `IncomingMessageDTO` + `MessageChannel` | ✅ | ✅ | ✅ `test_schemas` |

### Frontend (`frontend/`)

| Panel | Estado | ¿Funciona? | Tests |
|---|---|---|---|
| Chat RAG con streaming SSE | ✅ | ⚠️ Implementado, requiere API levantada + navegador | ❌ sin test |
| Subida de documentos (`/documents/ingest`) | ✅ | ⚠️ Idem | ❌ sin test |
| Visor de documentación técnica y Mermaid | ✅ | ⚠️ Idem | ❌ sin test |

### Infraestructura y automatización

| Elemento | Estado | ¿Funciona? | Notes |
|---|---|---|---|
| `Dockerfile` (multietapa 3.12-slim) | ✅ | ⚠️ build no verificado en esta máquina | — |
| `docker-compose.yml` (api, chromadb, frontend, prometheus, grafana) | ✅ | ✅ `config` válido | engine no activo localmente |
| `docker-compose.demo.yml` (postgres + mongo + api + frontend) | ✅ | ✅ YAML válido (pyyaml) | demo comercial PYME; seed en `scripts/init.sql` + `scripts/init-mongo.js` |
| `requirements.txt` | ✅ | ✅ | incluye chromadb, sentence-transformers, langchain-text-splitters, pyyaml, pypdf |
| `.github/workflows/ci.yml` (ruff + pytest + docker build) | ✅ | ✅ (CI/GitHub) | — |
| `.github/workflows/release.yml` (Release de tags `v*`) | ✅ | ✅ (CI/GitHub) | — |
| `scripts/release.sh` (bump + changelog + STATUS_APP + tag) | ✅ | ⚠️ Bash para Linux/CI | no ejecutable en Windows |

## 3. Funcionalidades implementadas (resumen)

1. **Configuración y estándares** — `constants.py` + `config.py` (Pydantic v2), `UPPER_SNAKE_CASE`.
2. **Prompts centralizados en YAML** — `prompts.yaml` (JSON Schema 2020-12) + `loader.py` con inyección de variables en runtime.
3. **LLM Factory híbrida** — `llm_factory.py`: `fallback`/`ollama`/`openai`/`deepseek` desde `.env` (`LLM_BASE_URL`, `LLM_API_KEY`).
4. **Arquitectura multi-agente** — Router (RAG_SEARCH, DOCUMENTATION, DATA_ANALYSIS, SECURITY, GENERAL_CHAT) + agentes RAG/Doc/Guard + Harness con ReAct trace y trazabilidad de tokens.
5. **Pipeline RAG** — ingesta de documentos (PDF/TXT/MD), chunking, embeddings, búsqueda vectorial, endpoint `POST /documents/ingest`.
6. **DTO estándar** — `app/schemas/message.py` (`IncomingMessageDTO` + `MessageChannel`) para desacoplar WhatsApp/Telegram/Web/n8n.
7. **Documentación técnica y gobernanza** — `documentation_skill.py` (Mermaid + manuales + `governance_manual` con matriz anti-inyección).
8. **Streaming SSE** en `/query` (sources→delta→usage→done) + frontend Streamlit con visor Mermaid renderizado.
9. **Observabilidad** — logging structlog (JSON), métricas Prometheus (`/metrics`) y `usage`/`trace` en las respuestas.
10. **Persistencia abstracta** — `BaseRepository`/`MemoryRepository`.
11. **Seguridad agéntica** — `guard_agent` + detección de prompt injection en `input_rails` + validación de `sources` en `output_rails`.
12. **CI/CD y releases** — workflows de CI y Release, helper de release que actualiza `CHANGELOGS.md` y `STATUS_APP.md`.
13. **Documentación de arquitectura** — `ARCHITECTURE.md` (diagramas Mermaid, catálogo de funciones con entrada/salida/tests, estado funcional y roadmap).
14. **Entorno demo comercial (PYME)** — `docker-compose.demo.yml` con PostgreSQL 16 y MongoDB 7 sembrados con datos dummy de `stock`, `pedidos` y `facturas` (`scripts/init.sql` + `scripts/init-mongo.js`), más API y frontend para la demo completa.
15. **LLM Factory: `OLLAMA_API_KEY`** — auth Bearer opcional para servidores Ollama privados (prioridad de `LLM_API_KEY` compartida) e intenciones normativas `SECURITY_AUDIT`/`DATA_QUERY` con prioridad fail-closed del enrutado de seguridad.
11. **CRUD REST** de items y endpoints de salud/saludo.

---

## 4. Pendientes y limitaciones

| Pendiente / limitación | Estado | Impacto |
|---|---|---|
| **Motor Docker en activación (WSL2)** | 🟡 | Ver sección 6. `VirtualMachinePlatform` ✅ habilitada; **falta 2º reinicio** para aplicar `Microsoft-Windows-Subsystem-Linux` + `HypervisorPlatform` (script elevado ya lanzado). Impide `docker-compose up` y la verificación en contenedor. |
| **Backends "reales" no ejercitados** | 🟡 | ChromaDB, sentence-transformers y Ollama están definidos, pero el código usa por defecto `memory` + `hash` + `FallbackLLM`. No se ha verificado la integración real con esos servicios. |
| **MCP (`app/agent/mcp/`)** | 🟡 | Solo docstring/placeholder; sin clientes implementados. |
| **Agente de análisis de datos** | 🟡 | La intención `DATA_ANALYSIS` existe, pero enruta al `RAGAgent` (no hay agente analítico dedicado). |
| **Intención `SECURITY`** | ✅ | Clasifica y responde vía el agente de seguridad del `harness` (`_guard_agent_report`). |
| **Detección de prompt injection** | 🟡 | Basada en patrones heurísticos; no es un sanitizador completo. |
| **Frontend** | ✅ | Visor Mermaid renderizado y chat con historial; requiere API levantada y navegador. |
| **Memoria conversacional multi-turno** | ✅ | El frontend persiste historial en `session_state`. |
| **Test dedicado de `config.py`** | ✅ | Añadido `tests/unit/test_config.py`. |
| **Build de imagen Docker** | ⏳ | No verificado en esta máquina (solo `docker compose config`). |

## 5. Estado de Git

El repositorio está en `main`. Hay **cambios sin commitear** correspondientes a la
implementación de la v1.0.0 (6 fases) y a los complementos del 2026-12-30:

- Nuevos: `docker-compose.demo.yml`, `scripts/init.sql`, `scripts/init-mongo.js`.
- Modificados: `app/core/config.py` (`OLLAMA_API_KEY`), `app/core/constants.py`
  (aliases `SECURITY_AUDIT`/`DATA_QUERY`), `app/agent/llm.py` y `llm_factory.py`
  (auth Bearer Ollama), `app/agent/agents/router_agent.py` (prioridad fail-closed),
  `app/agent/prompts/prompts.yaml`, `.env.example`, `README.md`, `CHANGELOGS.md`,
  `STATUS_APP.md`, `tests/unit/test_agents.py`, `tests/unit/test_llm_factory.py`.

> Los artefactos locales de diagnóstico (`.diag.txt`, `.docker-check.txt`) se
> eliminaron del directorio raíz. El log de activación de Windows
> (`.wsl-feature-enable.log`) queda fuera de Git por el patrón `*.log`.

Últimos commits:
```
6b6a748 update and test
d6a20d1 ulti-agent
51bf53a feat(docs): skill de documentación y gobernanza + frontend Streamlit
```

---

## 6. Bitácora — Activación del motor Docker (WSL2)

Trabajo de activación del motor de Docker (backend WSL2) realizado el **2026-12-30**;
bloqueante para la verificación TDD dentro del contenedor (Fase 5).

| Paso | Acción | Resultado |
|---|---|---|
| 1 | `docker version` inicial | ❌ Daemon inactivo — `npipe://./pipe/dockerDesktopLinuxEngine` no encontrado |
| 2 | `Enable-WindowsOptionalFeature -FeatureName VirtualMachinePlatform` | ⚠️ Rechazado: **requiere elevación (UAC)** |
| 3 | `wsl --status` | ❌ *"WSL2 no se puede iniciar porque la virtualización no está habilitada"* — sin distros instaladas |
| 4 | UAC elevado 1 (`wsl --install --no-distribution` + `VirtualMachinePlatform`) + **reinicio** | ✅ `VirtualMachinePlatform` = **1 (Habilitada)** · `HypervisorPresent=True` · Docker Desktop arranca |
| 5 | Diagnóstico de características (CIM, no elevado) | ⚠️ **Causa raíz**: `Microsoft-Windows-Subsystem-Linux` = **2 (Deshabilitada)** y `HypervisorPlatform` = 2 → WSL no arranca, el backend `docker-desktop` no se crea y el daemon cuelga |
| 6 | UAC elevado 2 (`.wsl-feature-fix.ps1`): habilitar `Microsoft-Windows-Subsystem-Linux` + `HypervisorPlatform` + `wsl --install --no-distribution` | ⏳ Script lanzado; **pendiente de aceptar el UAC y 2º reinicio** |
| 7 | `docker compose up --build -d` + `docker compose exec api pytest -v` + `docker compose -f docker-compose.demo.yml up --build -d` | ⏳ Pendiente (tras el 2º reinicio) |

> **Nota de build**: la imagen `api` instala `chromadb` + `sentence-transformers`
> vía pip dentro del Dockerfile; la primera compilación puede tardar **5–15 minutos**.

---

## 7. Conclusión

- **El código está funcional y la suite pasa en local: **126 passed** (1 test ChromaDB se ejecuta en el contenedor).**
- **`ruff check .` limpio**, los YAML de compose (principal + demo) válidos y **cobertura del 91% sobre `app/`**.
- **Pendientes principales**: completar la activación del motor Docker (2º
  reinicio WSL2, ver sección 6) y ejecutar la verificación en contenedor
  (`docker-compose exec api pytest -v`), ejercitar los backends reales
  (ChromaDB / sentence-transformers / Ollama / OpenAI) e implementar MCP.
- Para publicar el release: `./scripts/release.sh patch` actualizará `APP_VERSION`,
  `CHANGELOGS.md`, `STATUS_APP.md` y creará el tag `v1.0.1`.