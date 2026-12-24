# STATUS_APP — Estado del proyecto `rag-assistant-poc`

> Revisión funcional del repositorio a fecha de hoy. Incluye qué hay implementado,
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
| `pytest -v` (suite completa) | ✅ **69 passed** (52 unit + 17 integration) | hoy |
| `pytest -m unit` | ✅ **52 passed** | hoy |
| `pytest -m integration` | ✅ **17 passed** | hoy |
| `ruff check .` | ✅ **All checks passed!** | hoy |
| `docker compose config --quiet` | ✅ **exit 0** (YAML válido) | hoy |
| `docker-compose exec api pytest -v` | ⏳ **No ejecutable** — daemon de Docker inactivo (requiere reiniciar el equipo para activar WSL2). El CLI existe (Docker 29.10.2) pero el motor no responde. | — |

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
| `agents/router_agent.py` — intenciones (RAG_SEARCH, DOCUMENTATION, DATA_ANALYSIS, SECURITY_CHECK, GENERAL_CHAT) | ✅ | ✅ Sí | ✅ `test_agents` |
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
| `prompts/prompts.yaml` — prompts estructurados | ✅ | ✅ | ✅ `test_prompts` |
| `prompts/loader.py` — loader Pydantic v2 (singleton) | ✅ | ✅ | ✅ |
| `prompts/rag_prompts.py` — `SYSTEM_RAG_PROMPT` + `build_rag_prompt` | ✅ | ✅ | ✅ |
| `mcp/` | 🟡 | ❌ | ❌ |
| `llm.py` — `LLMProvider` (Fallback / Ollama) | ✅ | ✅ (Fallback por defecto) | 🟡 sin test directo |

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
| `requirements.txt` | ✅ | ✅ | incluye chromadb, sentence-transformers, langchain-text-splitters, pyyaml, pypdf |
| `.github/workflows/ci.yml` (ruff + pytest + docker build) | ✅ | ✅ (CI/GitHub) | — |
| `.github/workflows/release.yml` (Release de tags `v*`) | ✅ | ✅ (CI/GitHub) | — |
| `scripts/release.sh` (bump + changelog + tag) | ✅ | ⚠️ Bash para Linux/CI | no ejecutable en Windows |

## 3. Funcionalidades implementadas (resumen)

1. **Configuración y estándares** — `constants.py` + `config.py` (Pydantic v2), `UPPER_SNAKE_CASE`.
2. **Prompts centralizados en YAML** — `prompts.yaml` + `loader.py` (validación Pydantic v2).
3. **Arquitectura multi-agente** — Router (5 intenciones) + agentes RAG/Doc/Guard + Harness con ReAct y fallback.
4. **Pipeline RAG** — ingesta de documentos (PDF/TXT/MD), chunking, embeddings, búsqueda vectorial, endpoint de ingesta.
5. **Documentación técnica y gobernanza** — `documentation_skill.py` (Mermaid + 5 manuales).
6. **Streaming SSE** en `/query` + frontend Streamlit (chat, subida, docs).
7. **Observabilidad** — logging structlog (JSON) y métricas Prometheus (`/metrics`).
8. **Persistencia abstracta** — `BaseRepository`/`MemoryRepository`.
9. **Seguridad agéntica** — `guard_agent` + detección de prompt injection en `input_rails`.
10. **CI/CD y releases** — workflows de CI y Release, helper de release, changelog automático.
11. **CRUD REST** de items y endpoints de salud/saludo.

---

## 4. Pendientes y limitaciones

| Pendiente / limitación | Estado | Impacto |
|---|---|---|
| **Motor Docker no activo** (daemon inactivo, WSL2 requiere reinicio) | ⏳ | Impide `docker-compose up` y la verificación en contenedor |
| **Backends "reales" no ejercitados** | 🟡 | ChromaDB, sentence-transformers y Ollama están definidos, pero el código usa por defecto `memory` + `hash` + `FallbackLLM`. No se ha verificado la integración real con esos servicios. |
| **MCP (`app/agent/mcp/`)** | 🟡 | Solo docstring/placeholder; sin clientes implementados. |
| **Agente de análisis de datos** | 🟡 | La intención `DATA_ANALYSIS` existe, pero enruta al `RAGAgent` (no hay agente analítico dedicado). |
| **Intención `SECURITY_CHECK`** | 🟡 | Clasifica, pero responde vía `RAGAgent` de fallback; la seguridad real la aporta el `guard_agent`. |
| **Detección de prompt injection** | 🟡 | Basada en patrones heurísticos; no es un sanitizador completo. |
| **Frontend** | 🟡 | Sin cobertura de tests; requiere API levantada y navegador. Los diagramas Mermaid se muestran como código, no renderizados. |
| **Memoria conversacional multi-turno** | 🟡 | El chat no persiste historial entre preguntas. |
| **Test dedicado de `config.py`** | 🟡 | Pendiente añadir `test_config` (Settings). |
| **Build de imagen Docker** | ⏳ | No verificado en esta máquina (solo `docker compose config`). |

## 5. Estado de Git

El repositorio está en `main`. Hay **cambios sin commitear** correspondientes a la
última iteración (guard_agent, release automation y ampliaciones):

- Modificados: `AGENTS.md`, `CHANGELOGS.md`, `app/agent/agents/*`, `app/agent/harness.py`,
  `app/agent/rails/input_rails.py`, `app/core/constants.py`, `tests/unit/test_agents.py`.
- Nuevos: `.github/workflows/release.yml`, `app/agent/agents/guard_agent.py`, `scripts/`,
  `tests/unit/test_guard.py`.

Últimos commits:
```
51bf53a feat(docs): skill de documentación y gobernanza + frontend Streamlit
2161460 add rag
573d762 add monitor and ci_cd
```

---

## 6. Conclusión

- **El código está funcional y la suite pasa al 100% en local (69 tests: 52 unit + 17 integration).**
- **Ningún test está roto**: todos los módulos con tests están en verde.
- **Pendientes principales**: activar el motor Docker para la verificación en
  contenedor, ejercitar los backends reales (ChromaDB / sentence-transformers /
  Ollama), implementar MCP y consolidar la cobertura del frontend y de `config.py`.
- La deuda de **commits sin subir** conviene resolverla antes de publicar un release `v1.0.0`.