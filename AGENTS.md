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
| `harness.py` | **Arnés de ejecución**: controla el bucle ReAct (Razonamiento → Acción → Observación), gestiona las excepciones del LLM y aplica la política de reintentos antes de emitir la respuesta final. |
| `agents/` | Definición de **roles y comportamientos** del agente RAG (perfil, personalidad, alcance de tareas). |
| `tools/` | **Herramientas ejecutables** invocables por el agente (búsqueda vectorial, extracción de metadatos PDF, etc.), registradas mediante el decorador `@tool`. |
| `rails/` | **Guardarraíles**: de entrada (`input_rails.py`, sanitización y anti-prompt-injection) y de salida (`output_rails.py`, validación de respuestas contra esquemas Pydantic). |
| `prompts/` | **Plantillas centralizadas** de System Prompts (p. ej. `SYSTEM_RAG_PROMPT`). |
| `mcp/` | **Clientes y configuración** para herramientas estandarizadas MCP (Model Context Protocol). |
| `skills/` | **Habilidades complejas** empaquetadas (`BaseSkill`): ingesta de documentos (`ingestion_skill.py`) y documentación técnica (`documentation_skill.py`). |

Flujo de ejecución: `AgentHarness.run()` → validación de entrada (`rails`) → recuperación (`retriever_tool` sobre `VectorStore`) → inyección del contexto en `SYSTEM_RAG_PROMPT` (`prompts/`) → LLM con reintentos → validación de salida (`rails`) → respuesta (JSON o streaming SSE).

## Frontend (Streamlit)

Aplicación independiente en `frontend/` (no importada por la API) que consume la
API vía HTTP sobre el puerto 8501. Proporciona tres paneles:

- **Chat** — streaming SSE contra `/api/v1/query` (`stream=true`).
- **Subida de documentos** — `POST /api/v1/documents/ingest`.
- **Documentación técnica** — `GET /api/v1/documentation/{kind}` generada por el `DocumentationSkill`.

La URL de la API se configura con la variable de entorno `API_URL`
(por defecto `http://api:8000` dentro de la red de Docker).
