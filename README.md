# rag-assistant-poc

**RAG Assistant PoC — v1.0.0 "Production-Ready"**

PoC de Generación Aumentada por Recuperación (RAG) con arquitectura limpia,
multi-agente y gobernanza agéntica, expuesto como API REST (FastAPI) con
frontend en Streamlit y observabilidad Prometheus/Grafana.

## Funcionalidades (v1.0.0)

| Fase | Componente | Estado |
|---|---|---|
| 1 | **Prompts externalizados** — `app/agent/prompts/prompts.yaml` (`role`, `instructions`, `constraints`, `output_format` JSON Schema, `examples`) + loader Pydantic v2 singleton (`loader.py`) | ✅ |
| 1 | **LLM Factory híbrida** — `llm_factory.py`: `fallback` / `ollama` / `openai` / `deepseek` desde `.env` (`LLM_BASE_URL`, `LLM_API_KEY`, `OPENAI_API_KEY`, `DEEPSEEK_API_KEY`, `OLLAMA_BASE_URL`, `OLLAMA_API_KEY`) | ✅ |
| 2 | **Orquestación multi-agente** — `router_agent.py` (intenciones `RAG_SEARCH`, `DOCUMENTATION`, `DATA_ANALYSIS`/`DATA_QUERY`, `SECURITY`/`SECURITY_AUDIT`, `GENERAL_CHAT`), `rag_agent.py`, `doc_agent.py`, `guard_agent.py` + `harness.py` (bucle ReAct, reintentos, trace, FinOps) | ✅ |
| 2 | **Guardarraíles** — `app/agent/rails/`: `input_rails.py` (sanitización + anti-prompt-injection) y `output_rails.py` (validación de salida) | ✅ |
| 3 | **Pipeline RAG real** — ChromaDB (`chromadb/chroma`), embeddings (`sentence-transformers`), chunking ~500 tokens/overlap 50, `POST /api/v1/documents/ingest` | ✅ |
| 4 | **Streaming SSE** — `POST /api/v1/query?stream=true` (eventos `sources` → `delta` → `usage` → `done`) | ✅ |
| 4 | **Frontend Streamlit (8501)** — chat streaming, subida de documentos, visor de diagramas Mermaid | ✅ |
| 4 | **Entorno demo** — `docker-compose.demo.yml` + `scripts/init.sql` (PostgreSQL) + `scripts/init-mongo.js` (MongoDB) con datos dummy de stock/pedidos/facturas para PYMEs | ✅ |
| 5 | **Releases** — `scripts/release.sh` (bump SemVer + `CHANGELOGS.md` + `STATUS_APP.md` + tag git) y workflows CI/CD | ✅ |
| 5 | **TDD** — 122 tests (unit + integration) en verde, `ruff check .` limpio | ✅ |

## Quick start

```bash
# 1) Entorno de desarrollo completo (API + ChromaDB + frontend + observabilidad)
docker compose up --build -d

# 2) Entorno de demostración comercial (PostgreSQL + MongoDB + datos dummy)
docker compose -f docker-compose.demo.yml up --build -d

# 3) Verificación TDD dentro del contenedor
docker compose exec api pytest -v

# 4) Verificación local
python -m pytest -v
python -m ruff check .
```

## Endpoints principales

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/api/v1/health` | Estado del servicio |
| POST | `/api/v1/query` | Consulta RAG (JSON o SSE con `stream=true`) |
| POST | `/api/v1/documents/ingest` | Ingesta de PDF/TXT/MD |
| GET | `/api/v1/documentation/{kind}` | Manuales y diagramas Mermaid |
| GET | `/metrics` | Métricas Prometheus |

## Configuración

Copia `.env.example` a `.env` y elige los backends:

- `VECTOR_STORE_BACKEND=memory|chroma` · `EMBEDDING_BACKEND=hash|sentence_transformer`
- `LLM_BACKEND=fallback|ollama|openai|deepseek` (+ claves/URLs según proveedor)

> Referencias: `AGENTS.md` (convenciones), `ARCHITECTURE.md` (catálogo de
> funciones), `STATUS_APP.md` (estado funcional), `CHANGELOGS.md` (historial).

