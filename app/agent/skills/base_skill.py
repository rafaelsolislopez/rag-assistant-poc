"""Habilidades complejas (skills) empaquetadas del agente.

Una *skill* encapsula una capacidad de nivel superior, compuesta por una o más
herramientas atómicas (véase `app/agent/tools/`), y sigue la misma firma
asíncrona que el resto de la capa agéntica de runtime.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseSkill(ABC):
    """Contrato base para todas las habilidades complejas del agente."""

    name: str = "base_skill"
    description: str = ""

    @abstractmethod
    async def execute(self, *args: Any, **kwargs: Any) -> Any:
        """Ejecuta la habilidad y devuelve su resultado."""
        raise NotImplementedError
