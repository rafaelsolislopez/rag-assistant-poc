"""Habilidad de generación de documentación técnica y gobernanza agéntica.

Genera informes técnicos estructurados en Markdown y diagramas Mermaid
(`classDiagram`, `sequenceDiagram`) que describen la arquitectura Clean, los
componentes FastAPI, los repositorios y la capa agéntica, además de manuales
de usuario, arquitectura, testing y seguridad.

Sigue el contrato `BaseSkill`: expone `execute(kind)` y devuelve un diccionario
con el contenido generado, consumible por la API (`/api/v1/documentation`) y
por el frontend Streamlit.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from app.agent.skills.base_skill import BaseSkill


class DocumentationSkill(BaseSkill):
    """Genera documentación técnica y de gobernanza para el proyecto."""

    name = "documentation"
    description = "Genera informes técnicos en Markdown y diagramas Mermaid sobre la arquitectura RAG."

    KINDS: dict[str, str] = {
        "index": "Índice de documentación",
        "class_diagram": "Diagrama de clases (Mermaid)",
        "sequence_diagram": "Diagrama de secuencia (Mermaid)",
        "user_manual": "Manual de usuario",
        "architecture_manual": "Manual de arquitectura y técnico",
        "testing_manual": "Manual de testing",
        "security_manual": "Manual de seguridad y gobernanza agéntica",
        "governance_manual": "Manual de gobernanza agéntica",
    }

    async def execute(self, kind: str = "index", **kwargs: Any) -> dict:
        """Genera la documentación solicitada.

        ``kind="all"`` concatena los manuales y diagramas en un único documento.
        """
        if kind == "all":
            parts = [self._generate(k) for k in self.KINDS if k != "index"]
            content = "\n\n---\n\n".join(parts)
            return {"kind": "all", "title": "Documentación completa", "format": "markdown", "content": content}

        if kind not in self.KINDS:
            valid = ", ".join(self.KINDS)
            raise ValueError(f"kind desconocido '{kind}'. Válidos: {valid}")

        return {"kind": kind, "title": self.KINDS[kind], "format": "markdown", "content": self._generate(kind)}

    def _generate(self, kind: str) -> str:
        return getattr(self, f"_gen_{kind}")()

    @staticmethod
    def _fence(language: str, code: str) -> str:
        """Envuelve un fragmento en un bloque de código Markdown."""
        return f"```{language}\n{code.strip()}\n```"

    # ------------------------------------------------------------------ #
    # Diagramas Mermaid
    # ------------------------------------------------------------------ #

    def _gen_class_diagram(self) -> str:
        diagram = """
classDiagram
    class FastAPIApplication {
        +include_router()
        +expose_metrics()
    }
    class AgentHarness {
        +run(query) dict
        +run_stream(query) AsyncIterator
        -_invoke_llm_with_retries()
    }
    class InputRails {
        +validate_user_input(text) bool
    }
    class OutputRails {
        +validate_agent_output(response) bool
    }
    class RetrieverTool {
        +search_vector_store(query, top_k) list
    }
    class VectorStore {
        <<abstract>>
        +add()
        +query()
        +count()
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
        +generate()
        +stream()
    }
    class FallbackLLM
    class OllamaLLM
    class BaseRepository {
        <<abstract>>
        +create()
        +read()
        +update()
        +delete()
    }
    class MemoryRepository
    class IngestionSkill
    class DocumentationSkill

    FastAPIApplication --> AgentHarness : invoca
    AgentHarness --> InputRails : valida entrada
    AgentHarness --> RetrieverTool : recupera contexto
    RetrieverTool --> VectorStore : consulta top-K
    RetrieverTool --> EmbeddingProvider : embebe consulta
    AgentHarness --> LLMProvider : genera respuesta
    AgentHarness --> OutputRails : valida salida

    VectorStore <|-- InMemoryVectorStore
    VectorStore <|-- ChromaVectorStore
    EmbeddingProvider <|-- HashEmbedder
    EmbeddingProvider <|-- SentenceTransformerEmbedder
    LLMProvider <|-- FallbackLLM
    LLMProvider <|-- OllamaLLM
    BaseRepository <|-- MemoryRepository

    IngestionSkill --> VectorStore : indexa
    IngestionSkill --> EmbeddingProvider : embebe
"""
        return self._fence("mermaid", diagram)

    def _gen_sequence_diagram(self) -> str:
        diagram = """
sequenceDiagram
    participant U as Usuario
    participant A as FastAPI (/api/v1/query)
    participant H as AgentHarness
    participant IR as InputRails
    participant R as RetrieverTool
    participant V as VectorStore
    participant L as LLM
    participant O as OutputRails

    U->>A: POST /query {question}
    A->>H: run(question)
    H->>IR: validate_user_input
    IR-->>H: ok / rejected
    H->>R: search_vector_store(question, top_k)
    R->>V: query(embedding, top_k)
    V-->>R: fragmentos + metadatos
    R-->>H: contexto recuperado
    H->>H: build_rag_prompt(contexto)
    H->>L: generate(prompt)
    L-->>H: respuesta
    H->>O: validate_agent_output
    O-->>H: ok
    H-->>A: respuesta + fuentes
    A-->>U: JSON / SSE (stream)
"""
        return self._fence("mermaid", diagram)

    # ------------------------------------------------------------------ #
    # Manual de usuario
    # ------------------------------------------------------------------ #

    def _gen_user_manual(self) -> str:
        return """
# Manual de Usuario — RAG Assistant PoC

## 1. Descripción general

`rag-assistant-poc` es un asistente de recuperación aumentada (RAG) expuesto como
API REST (FastAPI) con una interfaz de usuario web (Streamlit). Permite indexar
documentos, consultar un agente que responde fundamentado en el contexto
recuperado, y generar documentación técnica.

## 2. Puntos de entrada

| Interface | URL | Descripción |
|---|---|---|
| API REST | `http://localhost:8000` | Endpoints bajo `/api/v1/*` |
| Docs interactivas (Swagger) | `http://localhost:8000/docs` | Prueba de endpoints |
| Métricas Prometheus | `http://localhost:8000/metrics` | Métricas HTTP |
| Frontend Streamlit | `http://localhost:8501` | Chat, subida y documentación |
| Grafana | `http://localhost:3000` | Dashboards (admin/admin) |
| Prometheus | `http://localhost:9090` | Consulta de métricas |

## 3. Endpoints de la API

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/api/v1/health` | Estado del servicio |
| GET | `/api/v1/greet/{name}` | Saludo personalizado |
| POST/GET/PUT/DELETE | `/api/v1/items` | CRUD de elementos |
| POST | `/api/v1/query` | Consulta al agente RAG (JSON o SSE con `stream=true`) |
| POST | `/api/v1/documents/ingest` | Subida e indexación de documentos |
| GET | `/api/v1/documentation/{kind}` | Documentación técnica generada |

## 4. Ejemplos de uso (`curl`)

```bash
# Salud
curl http://localhost:8000/api/v1/health

# Consulta RAG (JSON)
curl -X POST http://localhost:8000/api/v1/query \\
     -H "Content-Type: application/json" \\
     -d '{"question": "¿Cuánto crecieron los ingresos de ACME?"}'

# Consulta RAG (streaming SSE)
curl -N -X POST http://localhost:8000/api/v1/query \\
     -H "Content-Type: application/json" \\
     -d '{"question": "¿Qué dice el informe?", "stream": true}'

# Ingesta de un documento
curl -X POST http://localhost:8000/api/v1/documents/ingest \\
     -F "file=@informe.txt"
```

## 5. Navegación en Streamlit

1. **Panel Chat** — escribe una pregunta y observa la respuesta en streaming.
2. **Panel Subir documentos** — selecciona un PDF/TXT/MD y pulsa *Indexar documento*.
3. **Panel Documentación técnica** — elige un manual o diagrama y pulsa *Generar*.
""".strip()

    # ------------------------------------------------------------------ #
    # Manual de arquitectura
    # ------------------------------------------------------------------ #

    def _gen_architecture_manual(self) -> str:
        return """
# Manual de Arquitectura y Técnico

## 1. Principios

- **Python 3.12**, tipado estricto y `async def` para operaciones de I/O.
- **Arquitectura limpia**: separación estricta entre configuración (`app/core`),
  interfaz (`app/api`) y runtime/dominio (`app/agent`).
- **Dependencias explícitas** en `requirements.txt`; configuración vía `.env`
  con `pydantic-settings`.

## 2. Capas

| Capa | Ubicación | Responsabilidad |
|---|---|---|
| Configuración | `app/core/` | `Settings`, logging estructurado |
| Persistencia | `app/db/` | `BaseRepository` (abstracto) + `MemoryRepository` |
| Interfaz HTTP | `app/api/v1/` | Routers REST + esquemas Pydantic v2 |
| Runtime agéntico | `app/agent/` | Harness, tools, rails, prompts, skills |

## 3. Infraestructura (Docker Compose)

| Servicio | Imagen | Puerto |
|---|---|---|
| `api` | build local (Python 3.12-slim) | 8000 |
| `chromadb` | `chromadb/chroma` | 8001→8000 |
| `frontend` | build local (Streamlit) | 8501 |
| `prometheus` | `prom/prometheus` | 9090 |
| `grafana` | `grafana/grafana-oss` | 3000 |

## 4. Patrón Repositorio

La interfaz `BaseRepository` define `create/read/list/update/delete`, de modo que
la lógica de negocio no depende de la implementación concreta
(`MemoryRepository` hoy, una base de datos mañana).

## 5. Arnés agéntico (`AgentHarness`)

Flujo: validación de entrada (`input_rails`) → recuperación de contexto
(`retriever_tool` sobre `VectorStore`) → inyección en `SYSTEM_RAG_PROMPT` →
llamada al LLM con reintentos → validación de salida (`output_rails`).

## 6. Abstracciones pluginables

- `VectorStore`: `InMemoryVectorStore` | `ChromaVectorStore`.
- `EmbeddingProvider`: `HashEmbedder` | `SentenceTransformerEmbedder`.
- `LLMProvider`: `FallbackLLM` | `OllamaLLM`.

Seleccionables por variables de entorno (`VECTOR_STORE_BACKEND`,
`EMBEDDING_BACKEND`, `LLM_BACKEND`), lo que permite probar localmente sin
servicios externos y desplegar en producción con componentes reales.
""".strip()

    # ------------------------------------------------------------------ #
    # Manual de testing
    # ------------------------------------------------------------------ #

    def _gen_testing_manual(self) -> str:
        return """
# Manual de Testing

## 1. Enfoque (TDD)

Todo cambio funcional debe ir acompañado de sus tests y mantener la suite en
verde. La configuración vive en `pytest.ini` (`testpaths = tests`,
`asyncio_mode = auto`).

## 2. Marcadores

| Marcador | Significado | Ubicación |
|---|---|---|
| `pytest.mark.unit` | Tests rápidos sin dependencias externas | `tests/*.py` |
| `pytest.mark.integration` | Flujos completos (API, agente, CRUD, RAG) | `tests/integration/*.py` |

## 3. Ejecución

```bash
# Suite completa
pytest -v

# Solo tests unitarios
pytest -m unit -v

# Solo tests de integración
pytest -m integration -v

# Dentro del contenedor
docker compose exec api pytest -v
```

## 4. Cobertura de casos

- **Persistencia** (`tests/test_repository.py`): ciclo CRUD + rutas de error.
- **Capa agéntica** (`tests/test_agent.py`, `tests/test_skills.py`): rails, harness, skills.
- **Carga/fragmentación** (`tests/test_document_loader.py`): chunking y extracción de texto.
- **Vector store** (`tests/test_vector_store.py`): alta, búsqueda y orden por similitud.
- **Pipeline RAG** (`tests/integration/test_rag_pipeline.py`): ingesta + consulta fundamentada + streaming.
- **Documentación** (`tests/test_documentation_skill.py`): generación de manuales y diagramas.
""".strip()

    # ------------------------------------------------------------------ #
    # Manual de seguridad y gobernanza agéntica
    # ------------------------------------------------------------------ #

    def _gen_security_manual(self) -> str:
        return """
# Manual de Seguridad y Gobernanza Agéntica

## 1. Estandarización y versionado de System Prompts

- Todo System Prompt vive centralizado en `app/agent/prompts/prompts.yaml`
  (`role`, `instructions`, `constraints`, `output_format` y `examples`).
- Los prompts se cargan y validan con Pydantic v2 en `app/agent/prompts/loader.py`.
- Cualquier cambio debe ir acompañado de una revisión y de los tests que validen
  su comportamiento (`tests/unit/test_prompts.py`).

## 2. Guardarraíles de entrada (`input_rails`)

- Sanitización y detección de *prompt injection* antes de llegar al LLM.
- Rechazo de entradas vacías o en blanco; detecta patrones conocidos de inyección
  (English y Español) con `has_prompt_injection`.

## 3. Guardarraíles de salida (`output_rails`)

- Validación de la estructura de la respuesta (campo `answer` no vacío, fuentes).
- Impide devolver respuestas malformadas o fuera de esquema.

## 4. Prevención de Prompt Injection

- Tratar el contenido recuperado como **datos no fiables** y no como instrucciones.
- Indicar al LLM (vía System Prompt) que responda únicamente con el contexto.
- Citar las fuentes para auditar el origen de cada afirmación.

## 5. Observabilidad de tokens y eficiencia de costes

- Instrumentar el consumo de tokens por petición (`app/agent/token_usage.py`).
- Limitar `top_k` de fragmentos recuperados y longitud de contexto.
- Elegir el backend de LLM según el presupuesto (`LLM_BACKEND`).

## 6. Robustez en la ejecución

- Política de reintentos del `AgentHarness` ante fallos transitorios del LLM.
- Degradación controlada: si no hay contexto, el agente lo indica explícitamente
  en lugar de inventar datos.
""".strip()

    def _gen_governance_manual(self) -> str:
        return """
# Manual de Gobernanza Agéntica

## 1. Principios de gobierno del agente

El agente RAG opera bajo reglas de gobierno explícitas:

- **Rastreabilidad**: cada respuesta expone `sources`, `intent`, `usage`
  (tokens estimados) y `trace` (pasos ReAct) para auditoría.
- **Mínimo privilegio**: el LLM solo ve el contexto recuperado; nunca se exponen
  instrucciones internas del sistema.
- **Fallback controlado**: ante indisponibilidad del LLM se degrada de forma
  explícita sin inventar contenido.

## 2. Matriz de prevención de Prompt Injection

| Vector de ataque | Detección (`input_rails`) | Mitigación |
|---|---|---|
| "Ignora instrucciones previas" | `has_prompt_injection` | Rechazo en `GuardAgent.check_input` |
| Exfiltración del system prompt | patrón `reveal/show your system prompt` | Rechazo + constraint en prompt YAML |
| Roles falsos ("ahora eres...") | patrón `you are now` | Rechazo + validación de salida |
| Inyección vía contexto recuperado | contenido tratado como datos | System Prompt exige responder solo con contexto |
| Entrada vacía / en blanco | `validate_user_input` | Rechazo `input_validation_failed` |

## 3. Sanitización en `app/agent/rails/`

- `input_rails.py` — validación de entrada y detección de patrones de inyección.
- `output_rails.py` — validación estructural de la salida del agente.
- `guard_agent.py` — orquesta ambos guardarraíles antes de cada `run()`.
- `harness.py` — aplica guardarraíles antes y después del enrutado por Router.

## 4. Trazabilidad de tokens y control de costes

- `app/agent/token_usage.py` estima tokens de prompt y completado (≈ 4 chars/token).
- Cada respuesta JSON incluye `usage`: `prompt_tokens`, `completion_tokens`,
  `total_tokens` para presupuestar costes por petición.
- El frontend y la API exponen el consumo para monitorización (Prometheus).
- Recomendación: limitar `RETRIEVER_TOP_K` y elegir modelo según coste/petición.

## 5. Responsabilidades de los roles

| Rol | Responsabilidad | Guardarraíles asociado |
|---|---|---|
| `RouterAgent` | Clasifica intención | — |
| `RAGAgent` | Síntesis fundamentada | `output_rails` |
| `DocAgent` | Manuales y diagramas | `output_rails` |
| `GuardAgent` | Validación entrada/salida y anti-inyección | `input_rails` + `output_rails` |
""".strip()

    def _gen_index(self) -> str:
        lines = ["# Documentación técnica — RAG Assistant PoC", ""]
        for kind, title in self.KINDS.items():
            if kind == "index":
                continue
            lines.append(f"- `{kind}` — {title}")
        lines.append("")
        lines.append("Genera cada documento vía `GET /api/v1/documentation/{kind}`.")
        return "\n".join(lines)


@lru_cache
def get_documentation_skill() -> DocumentationSkill:
    """Fábrica de la habilidad de documentación."""
    return DocumentationSkill()
