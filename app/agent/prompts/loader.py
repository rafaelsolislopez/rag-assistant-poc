"""Carga y validación de System Prompts desde `prompts.yaml` (Pydantic v2).

Proporciona un gestor singleton (`get_prompt_loader`) que lee, valida y renderiza
los prompts estructurados definidos en YAML (role, instructions, constraints,
output_format y examples), con soporte para inyectar variables en runtime
(p. ej. ``{top_k}``, ``{collection}``).
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

_PROMPTS_DIR = Path(__file__).parent
DEFAULT_PROMPTS_FILE = _PROMPTS_DIR / "prompts.yaml"
_VARIABLE_PATTERN = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


class PromptSpec(BaseModel):
    """Especificación de un System Prompt."""

    role: str = "system"
    description: str = ""
    instructions: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    output_format: dict[str, object] = Field(default_factory=dict)
    examples: list[dict[str, object]] = Field(default_factory=list)


class PromptsFile(BaseModel):
    """Contenedor raíz del fichero de prompts."""

    version: int = 1
    prompts: dict[str, PromptSpec]


class PromptLoader:
    """Lee y valida `prompts.yaml` y renderiza prompts a partir de sus secciones."""

    def __init__(self, path: Path = DEFAULT_PROMPTS_FILE) -> None:
        self._path = Path(path)
        self._data: PromptsFile | None = None

    def load(self) -> PromptsFile:
        """Carga (una única vez) y valida el fichero de prompts."""
        if self._data is None:
            raw = self._path.read_text(encoding="utf-8")
            payload = yaml.safe_load(raw) or {}
            self._data = PromptsFile.model_validate(payload)
        return self._data

    def get_prompt(self, name: str) -> PromptSpec:
        """Devuelve la especificación de un prompt por su nombre."""
        data = self.load()
        if name not in data.prompts:
            raise KeyError(f"Prompt '{name}' no encontrado en {self._path}")
        return data.prompts[name]

    @staticmethod
    def _inject(text: str, variables: dict[str, object]) -> str:
        """Sustituye `{variable}` en el texto sin romper claves JSON/YAML (`{ id }`)."""

        def _replace(match: re.Match[str]) -> str:
            name = match.group(1)
            value = variables.get(name)
            if value is not None:
                return str(value)
            return match.group(0)

        if not variables:
            return text
        return _VARIABLE_PATTERN.sub(_replace, text)

    def render_system_prompt(self, name: str, **variables: object) -> str:
        """Compone el texto del System Prompt a partir de sus secciones.

        Permite inyectar variables en runtime mediante marcadores ``{nombre}``.
        """
        spec = self.get_prompt(name)
        parts: list[str] = []
        if spec.description:
            parts.append(spec.description)
        if spec.instructions:
            body = "\n".join(f"- {item}" for item in spec.instructions)
            parts.append(f"Instrucciones:\n{body}")
        if spec.constraints:
            body = "\n".join(f"- {item}" for item in spec.constraints)
            parts.append(f"Restricciones:\n{body}")
        if spec.output_format:
            import json

            parts.append(f"Formato de salida:\n{json.dumps(spec.output_format, ensure_ascii=False)}")
        joined = "\n\n".join(parts)
        return self._inject(joined, variables)


@lru_cache
def get_prompt_loader(path: str | None = None) -> PromptLoader:
    """Fábrica singleton del loader de prompts."""
    return PromptLoader(Path(path) if path is not None else DEFAULT_PROMPTS_FILE)
