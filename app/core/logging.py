"""Configuración de logging estructurado con `structlog` (emisión JSON).

Centraliza la configuración de structlog para que toda la aplicación emita
logs estructurados en formato JSON hacia stdout, consumibles por Prometheus,
Grafana Loki u otros agregadores.
"""

from __future__ import annotations

import logging

import structlog
from structlog.typing import FilteringBoundLogger


def configure_logging(level: int = logging.INFO) -> None:
    """Configura structlog para emitir logs estructurados en JSON a stdout."""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.WriteLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(*args: object, **kwargs: object) -> FilteringBoundLogger:
    """Devuelve un logger estructurado ya configurado."""
    return structlog.get_logger(*args, **kwargs)
