# TODO — Seguimiento del proyecto

> Última actualización: 2026-12-24

---

## ✅ Fase 1 — Inicialización (COMPLETADA)

- [x] Estructura de directorios: `app/core/`, `app/api/v1/`, `tests/` con `__init__.py`
- [x] `requirements.txt` (fastapi, uvicorn[standard], pydantic, pydantic-settings, httpx, pytest, structlog, prometheus-fastapi-instrumentator)
- [x] `.gitignore` actualizado (añadido `logs/`)
- [x] `.env.example` (ENVIRONMENT, PROJECT_NAME, LOG_LEVEL, PORT)
- [x] `app/core/config.py` — `Settings(BaseSettings)` + `get_settings()` con `@lru_cache`
- [x] `app/api/v1/health.py` — APIRouter con `GET /health` → `{status, service, environment}`
- [x] `app/main.py` — FastAPI, router bajo prefijo `/api/v1`, ruta raíz `/`
- [x] `tests/test_health.py` — tests con `httpx.AsyncClient` (200 + `status: ok`, 405 en POST, ruta raíz)
- [x] `Dockerfile` multietapa basado en `python:3.12-slim` (builder venv → runtime mínima)
- [x] `docker-compose.yml` — puerto 8000, volumen `./app`, healthcheck
- [x] Verificación local: **pytest 3/3 PASSED** y endpoint en vivo `http://localhost:8000/api/v1/health` → `{"status":"ok","service":"RAG Assistant PoC","environment":"local"}`
- [x] Python 3.12 instalado (winget) y `.venv` creado con dependencias

---

## ⏳ Pendientes

### Entorno / Infraestructura

- [ ] **Instalar Docker Desktop (+ WSL2)** y verificar la Fase 3:
      `docker compose up --build -d` + `GET http://localhost:8000/api/v1/health`
- [ ] Crear `.env` local a partir de `.env.example` (NO versionar)

### Código / Mejoras técnicas

- [ ] Crear `AGENTS.md` con las convenciones de arquitectura limpia y TDD referenciadas en la planificación de la Fase 1 (el fichero aún no existe)
- [ ] Parametrizar el puerto en `Dockerfile`: el `CMD` actual usa `8000` fijo; usar la variable `PORT` de `Settings` para mantener coherencia con `docker-compose.yml`
- [ ] Activar hot-reload en desarrollo: `uvicorn --reload` en el comando del contenedor (ya se monta `./app` como volumen)
- [ ] Integrar `structlog` (logging estructurado) — dependencia ya en `requirements.txt` pero sin integrar en `main.py`
- [ ] Integrar `prometheus-fastapi-instrumentator` (métricas en `/metrics`) — dependencia ya en `requirements.txt` pero sin integrar
- [ ] Añadir tests de configuración (`Settings` carga variables de entorno / `.env`)

### Gestión del repositorio

- [ ] Commit y push de la Fase 1: `git add -A && git commit -m "add fastapi"` y `git push`
