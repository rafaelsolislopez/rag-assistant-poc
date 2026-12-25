# ARQUITECTURA — `rag-assistant-poc` v1.0.0

> Documento de referencia para que una IA o desarrollador externo interprete el
> estado actual de la aplicación: arquitectura, diagramas, funciones (con
> entradas/salidas/acciones), tests asociados, puntos funcionales, no funcionales
> y mejoras propuestas.
>
> **Versión:** `1.0.0` · **Stack:** Python 3.12 · FastAPI · Pydantic v2 ·
> pydantic-settings · ChromaDB · sentence-transformers · Streamlit · Docker.

---

## 1. Resumen de estado (verificación)

| Comprobación | Resultado |
|---|---|
| Suite completa `pytest -v` | ✅ **115 passed** |
| Lint `ruff check .` | ✅ All checks passed |
| `docker compose config` (YAML) | ✅ Válido |
| Ejecución en contenedor `docker-compose exec api pytest -v` | ⏳ Pendiente (daemon Docker inactivo, requiere reinicio WSL2) |
| `APP_VERSION` | ✅ `1.0.0` |

**Convención de estados de componentes:**
- ✅ **Funciona** — implementado y con tests en verde.
- ⚠️ **Funciona en local / no verificado** — backend por defecto, pendiente de validar en contenedor.
- 🟡 **Parcial / placeholder** — estructura sin funcionalidad real.
- ❌ **No implementado** — solo esqueleto.

---

## 2. Vista de arquitectura (Clean Architecture)

```mermaid
flowchart TB
    subgraph Integraciones["Integraciones / Canales"]
        W[WhatsApp] --> DTO
        T[Telegram] --> DTO
        W2[Web / Streamlit] --> DTO
        N[n8n] --> DTO
    end

    subgraph Interfaz["Capa de interfaz HTTP (app/api/v1)"]
        DTO[IncomingMessageDTO]
        Q[POST /query]
        I[POST /documents/ingest]
        D[GET /documentation]
        H[GET /health]
        R[CRUD /items]
    end

    subgraph Dominio["Capa agéntica / dominio (app/agent)"]
        HARNESS[AgentHarness]
        ROUTER[RouterAgent]
        GUARD[GuardAgent]
        RAG[RAGAgent]
        DOC[DocAgent]
        SKILLS[Skills]
        TOOLS[Tools]
        PROMPTS[Prompts loader]
        LLMF[LLMFactory]
    end

    subgraph Infra["Infraestructura (docker-compose)"]
        CHROMA[(ChromaDB :8000)]
        OLLAMA[Ollama/Cloud LLM]
        PROM[Prometheus]
        GRAF[Grafana]
    end

    Q --> HARNESS
    I --> SKILLS
    D --> SKILLS
    HARNESS --> GUARD
    HARNESS --> ROUTER
    ROUTER --> RAG
    ROUTER --> DOC
    HARNESS --> RAG
    SKILLS --> TOOLS
    TOOLS --> CHROMA
    RAG --> LLMF --> OLLAMA
    DTO --> Q
    HARNESS --> PROM
    PROM --> GRAF
```

---

## 3. Diagrama de clases (Mermaid `classDiagram`)

```mermaid
classDiagram
    class AgentHarness {
        +run(user_input: str) dict
        +run_stream(user_input: str) AsyncIterator
        -_route(intent, user_input) dict
        -_guard_agent_report(user_input) dict
        -_trace(intent) list
        -_agent_name(intent) str
    }
    class RouterAgent {
        +classify(user_input: str) Intent
    }
    class Intent {
        <<enum>>
        RAG_SEARCH
        DOCUMENTATION
        DATA_ANALYSIS
        SECURITY
        GENERAL_CHAT
    }
    class GuardAgent {
        +check_input(user_input) GuardResult
        +check_output(response) GuardResult
    }
    class GuardResult {
        +ok: bool
        +reason: str
    }
    class RAGAgent {
        -intent: str
        +run(query) dict
        +stream(query) AsyncIterator
    }
    class DocAgent {
        +run(user_input) dict
        +stream(user_input) AsyncIterator
        -_detect_kind(user_input) str
    }
    class BaseSkill {
        <<abstract>>
        +name: str
        +description: str
        +execute(*args, **kwargs) Any
    }
    class IngestionSkill {
        +execute(content, filename, metadata) dict
    }
    class DocumentationSkill {
        +execute(kind) dict
        -_generate(kind) str
    }
    class VectorStore {
        <<abstract>>
        +add(...)
        +query(...)
        +count(...)
        +reset()
    }
    class InMemoryVectorStore
    class ChromaVectorStore
    class EmbeddingProvider {
        <<abstract>>
        +embed(text) list
    }
    class HashEmbedder
    class SentenceTransformerEmbedder
    class LLMProvider {
        <<abstract>>
        +generate(prompt, context) str
        +stream(prompt, context) AsyncIterator
    }
    class FallbackLLM
    class OllamaLLM
    class OpenAILLM
    class LLMFactory {
        +create() LLMProvider
        +describe() dict
    }
    class PromptLoader {
        +load() PromptsFile
        +get_prompt(name) PromptSpec
        +render_system_prompt(name, **variables) str
    }
    class IncomingMessageDTO {
        +text: str
        +channel: MessageChannel
        +session_id: str
        +user_id: str
        +metadata: dict
    }
    class MessageChannel {
        <<enum>>
        WHATSAPP
        TELEGRAM
        WEB
        N8N
        API
    }

    AgentHarness --> RouterAgent
    AgentHarness --> GuardAgent
    AgentHarness --> RAGAgent
    AgentHarness --> DocAgent
    RouterAgent ..> Intent
    AgentHarness ..> Intent
    RAGAgent --> LLMProvider
    RAGAgent --> VectorStore
    IngestionSkill ..> VectorStore
    IngestionSkill ..> EmbeddingProvider
    BaseSkill <|-- IngestionSkill
    BaseSkill <|-- DocumentationSkill
    VectorStore <|-- InMemoryVectorStore
    VectorStore <|-- ChromaVectorStore
    EmbeddingProvider <|-- HashEmbedder
    EmbeddingProvider <|-- SentenceTransformerEmbedder
    LLMProvider <|-- FallbackLLM
    LLMProvider <|-- OllamaLLM
    LLMProvider <|-- OpenAILLM
    LLMFactory ..> LLMProvider
    Q ..> IncomingMessageDTO
```

---

## 4. Catálogo de funciones (entrada → salida → acciones → tests)

### 4.1 Capa agéntica (`app/agent/`)

| Función / clase | Entrada | Salida | Acciones | Estado | Tests |
|---|---|---|---|---|---|
| `AgentHarness.run(user_input: str)` | `str` | `dict` (`status`, `answer`, `sources`, `intent`, `usage`, `trace`) | Valida entrada (Guard), clasifica (Router), enruta (ReAct), valida salida | ✅ | `test_agent`, `test_full_pipeline`, `test_full_flow` |
| `AgentHarness.run_stream(user_input: str)` | `str` | `AsyncIterator[dict]` (eventos SSE) | Igual que `run` pero emite `sources`/`delta`/`usage`/`done` | ✅ | `test_full_pipeline` |
| `RouterAgent.classify(user_input: str)` | `str` | `Intent` | Heurística por palabras clave → intención | ✅ | `test_agents` |
| `GuardAgent.check_input(user_input: str)` | `str` | `GuardResult` | Validación de vacío + `has_prompt_injection` | ✅ | `test_guard` |
| `GuardAgent.check_output(response: dict)` | `dict` | `GuardResult` | `validate_agent_output` (answer + sources) | ✅ | `test_guard` |
| `RAGAgent.run(query: str)` | `str` | `dict` | Recupera top-K, inyecta contexto en prompt, genera vía LLM con reintentos | ✅ | `test_agents`, `test_full_pipeline` |
| `RAGAgent.stream(query: str)` | `str` | `AsyncIterator[dict]` | Igual que `run` en modo streaming con `usage` | ✅ | `test_full_pipeline` |
| `DocAgent.run(user_input: str)` | `str` | `dict` | Detecta `kind` y genera documento vía `DocumentationSkill` | ✅ | `test_agents` |
| `DocAgent.stream(user_input: str)` | `str` | `AsyncIterator[dict]` | Emite la documentación como flujo | ✅ | — |
| `LLMFactory.create()` | — | `LLMProvider` | Selecciona backend por `llm_backend` | ✅ | `test_llm_factory` |
| `LLMFactory.describe()` | — | `dict` | Descriptor del backend activo | ✅ | `test_llm_factory` |
| `PromptLoader.render_system_prompt(name, **vars)` | `str`, `**vars` | `str` | Renderiza prompt e inyecta variables | ✅ | `test_prompts` |

### 4.2 Herramientas y skills (`app/agent/tools/`, `app/agent/skills/`)

| Función | Entrada | Salida | Acciones | Estado | Tests |
|---|---|---|---|---|---|
| `load_document(content, filename)` | `str\|bytes`, `str` | `str` | Extrae texto (PDF perezoso, TXT/MD decodifican) | ✅ | `test_document_loader` |
| `chunk_text(text, chunk_size=500, overlap=50)` | `str` | `list[str]` | Fragmenta por palabras con solape | ✅ | `test_document_loader` |
| `search_vector_store(query, top_k=4, collection)` | `str` | `list[dict]` | Embebe query y consulta vector store | ✅ | `test_agent` |
| `IngestionSkill.execute(content, filename, metadata)` | `str\|bytes`, `str` | `dict` | Carga→fragmenta→embebe→indexa | ✅ | `test_full_pipeline`, `test_rag_pipeline` |
| `DocumentationSkill.execute(kind)` | `str` | `dict` | Genera manuales y diagramas Mermaid | ✅ | `test_documentation_skill` |
| `VectorStore.add/query/count/reset` | — | — | Interfaz abstracta | ✅ | `test_vector_store` |
| `EmbeddingProvider.embed(text)` | `str` | `list[float]` | Interfaz abstracta | ✅ | — |

### 4.3 Proveedores de LLM (`app/agent/llm.py`)

| Clase | Entrada | Salida | Acciones | Estado | Tests |
|---|---|---|---|---|---|
| `FallbackLLM.generate/stream` | `prompt`, `context` | `str` / `AsyncIterator` | Respuesta determinista con contexto | ✅ | — |
| `OllamaLLM.generate/stream` | `prompt`, `context` | `str` / `AsyncIterator` | HTTP a `OLLAMA_BASE_URL` (o `LLM_BASE_URL`) | ✅ | — |
| `OpenAILLM.generate/stream` | `prompt`, `context` | `str` / `AsyncIterator` | Chat Completions vía httpx (streaming SSE) | ✅ | `test_llm_factory` |

### 4.4 Capa de interfaz HTTP (`app/api/v1/`)

| Endpoint | Método | Entrada | Salida | Estado | Tests |
|---|---|---|---|---|---|
| `/api/v1/health` | GET | — | `status`, `service`, `environment` | ✅ | `test_health` |
| `/api/v1/greet/{name}` | GET | `name` | `message` | ✅ | `test_api_endpoints` |
| `/api/v1/items` | POST | `ItemCreate` | `ItemResponse` (201) | ✅ | `test_api_endpoints` |
| `/api/v1/items` | GET | — | `list[ItemResponse]` | ✅ | `test_api_endpoints` |
| `/api/v1/items/{id}` | GET/PUT/DELETE | `id` | `ItemResponse` / 204 | ✅ | `test_api_endpoints` |
| `/api/v1/query` | POST | `QueryRequest` (`question`, `stream`) | `QueryResponse` o SSE | ✅ | `test_api_endpoints`, `test_full_pipeline` |
| `/api/v1/documents/ingest` | POST | `UploadFile` | `DocumentIngestResponse` (201) | ✅ | `test_full_pipeline`, `test_rag_pipeline` |
| `/api/v1/documentation` | GET | — | `DocumentationResponse` (índice) | ✅ | `test_documentation` |
| `/api/v1/documentation/{kind}` | GET | `kind` | `DocumentationResponse` / 404 | ✅ | `test_documentation` |
| `/metrics` | GET | — | texto Prometheus | ✅ | `test_full_flow` |

---

## 5. Estado funcional por componente

### 5.1 Puntos que FUNCIONAN (✅ con tests en verde)

- **Configuración y estándares** — `app/core/config.py` (Settings pydantic-settings), `constants.py`, `logging.py` (structlog JSON), `changelog.py`.
- **Prompts estructurados** — `prompts.yaml` con `role/description/instructions/constraints/output_format (JSON Schema)/examples`; `loader.py` con inyección de variables en runtime.
- **LLM Factory híbrida** — `llm_factory.py` selecciona `fallback`/`ollama`/`openai`/`deepseek` desde `.env`.
- **Multi-agente** — Router (5 intenciones) + `RAGAgent`/`DocAgent`/`GuardAgent` + `AgentHarness` con ReAct `trace` y trazabilidad de tokens (`usage`).
- **Pipeline RAG** — carga PDF/TXT/MD, chunking ~500/overlap 50, embeddings, búsqueda top-K, endpoint `POST /documents/ingest`.
- **DTO estándar** — `app/schemas/message.py` (`IncomingMessageDTO` + `MessageChannel`) desacopla el origen del mensaje.
- **Documentación técnica y gobernanza** — `documentation_skill.py` (Mermaid + manuales + `governance_manual` con matriz anti-Prompt Injection).
- **Streaming SSE** — `POST /query?stream=true` con eventos `sources/delta/usage/done`.
- **Frontend Streamlit** — chat streaming con historial, subida de documentos, visor Mermaid renderizado.
- **Guardarraíles** — `input_rails` (sanitización + `has_prompt_injection`) y `output_rails` (validación de `answer`/`sources`).
- **Persistencia abstracta** — `BaseRepository`/`MemoryRepository` + CRUD `/items`.
- **Observabilidad** — `/metrics` Prometheus + logging JSON.
- **CI/CD y releases** — workflows GitHub Actions, `scripts/release.sh` (actualiza `CHANGELOGS.md` y `STATUS_APP.md`).

### 5.2 Puntos PARCIALES / PENDIENTES (🟡 / ⚠️)

| Componente | Estado | Detalle |
|---|---|---|
| **Backends reales (ChromaDB / sentence-transformers / Ollama / OpenAI)** | 🟡 | Definidos y con factory, pero por defecto se usan `InMemoryVectorStore` + `HashEmbedder` + `FallbackLLM`. La integración real con servicios externos **no se ha ejercitado** end-to-end. |
| **Verificación en contenedor** | ⚠️ | `docker-compose exec api pytest -v` pendiente (daemon Docker inactivo; requiere reinicio WSL2). |
| **MCP (`app/agent/mcp/`)** | 🟡 | Solo docstring/placeholder, sin clientes implementados. |
| **Detección de Prompt Injection** | 🟡 | Basada en patrones heurísticos; no es un sanitizador semántico completo. |
| **Agente de análisis de datos** | 🟡 | `DATA_ANALYSIS` enruta a `RAGAgent` con `intent` específico (no hay un agente analítico dedicado con herramientas de cálculo). |
| **Frontend cobertura** | 🟡 | Sin tests de frontend (requiere API levantada y navegador). |

### 5.3 Puntos NO funcionales a corto plazo (❌ / deuda)

| Item | Detalle |
|---|---|
| **Memoria conversacional persistida en backend** | El historial se guarda en `session_state` del frontend; el agente no persiste conversación multi-turno entre peticiones. |
| **Autenticación/autorización** | No existe control de acceso sobre la API. |
| **Persistencia de documentos indexados** | El vector store en memoria se resetea entre reinicios; ChromaDB persiste solo si se activa el backend. |

---

## 6. Configuración por variables de entorno (`.env`)

| Variable | Valores | Por defecto | Descripción |
|---|---|---|---|
| `ENVIRONMENT` | `local`/`dev`/`prod` | `local` | Entorno de ejecución |
| `LOG_LEVEL` | DEBUG..CRITICAL | `INFO` | Nivel de logging |
| `VECTOR_STORE_BACKEND` | `memory`/`chroma` | `memory` | Almacén vectorial |
| `CHROMA_HOST` / `CHROMA_PORT` | — | `chromadb`/`8000` | Conexión ChromaDB |
| `EMBEDDING_BACKEND` | `hash`/`sentence_transformer` | `hash` | Embeddings |
| `LLM_BACKEND` | `fallback`/`ollama`/`openai`/`deepseek` | `fallback` | Proveedor LLM |
| `LLM_BASE_URL` / `LLM_API_KEY` | — | — | LLM compartido (Ollama/VM/gateway) |
| `OPENAI_API_KEY`/`DEEPSEEK_API_KEY` | — | — | Claves Cloud |
| `RETRIEVER_TOP_K` | entero | `4` | Fragmentos recuperados |
| `MAX_RETRIES` | entero | `2` | Reintentos del LLM |

---

## 7. Cómo ejecutar

```bash
# Dependencias
python -m venv .venv && .\.venv\Scripts\Activate.ps1   # Windows
pip install -r requirements.txt

# Tests
pytest -v               # suite completa (115)
pytest -m unit -v       # solo unitarios
pytest -m integration -v  # solo integración

# Lint
ruff check .

# API local
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend && streamlit run main.py --server.port 8501

# En contenedor (requiere daemon Docker activo)
docker compose up --build -d
docker compose exec api pytest -v
```

---

## 8. Mejoras propuestas (roadmap)

1. **Ejercitar backends reales** — activar ChromaDB + `sentence_transformer` + Ollama/OpenAI end-to-end y añadir tests de integración marcados `@pytest.mark.integration`.
2. **Verificación en contenedor** — reiniciar equipo (WSL2) y ejecutar `docker-compose exec api pytest -v`.
3. **Memoria conversacional persistente** — añadir repositorio de conversaciones (multi-turno) desacoplado del frontend.
4. **Agente analítico dedicado** — implementar `DataAnalysisAgent` con herramientas de agregación/estadística sobre los documentos.
5. **Sanitizador semántico anti-Prompt Injection** — pasar de heurística a un modelo/reglas más robusto.
6. **Autenticación** — añadir API keys / OAuth a los endpoints.
7. **MCP** — implementar clientes Model Context Protocol en `app/agent/mcp/`.
8. **Tests de frontend** — smoke tests con `pytest` + navegador headless.
9. **Observabilidad de costes** — persistir `usage` por petición a una base de métricas para control de presupuesto.