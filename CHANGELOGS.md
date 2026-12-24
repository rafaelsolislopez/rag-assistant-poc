# Changelog

> Registro de cambios y estado del proyecto `rag-assistant-poc`.
> Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [Versionado Semántico](https://semver.org/lang/es/).
> Fichero único: unifica el histórico de cambios (lo ya hecho), el estado y el backlog de pendientes.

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