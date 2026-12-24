"""Agente guardián: validación de entrada/salida y prevención de Prompt Injection.

Componen los guardarraíles (`rails/`) y la detección de *prompt injection* en
un único punto de control reutilizable por el `AgentHarness`.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.agent.rails.input_rails import has_prompt_injection, validate_user_input
from app.agent.rails.output_rails import validate_agent_output


@dataclass
class GuardResult:
    """Resultado de una validación del guard_agent."""

    ok: bool
    reason: str = ""


class GuardAgent:
    """Valida entradas y salidas y previene *prompt injection*."""

    def __init__(self) -> None:
        self._input_rails = validate_user_input
        self._output_rails = validate_agent_output

    def check_input(self, user_input: str) -> GuardResult:
        """Valida la entrada del usuario (vacía/inyección)."""
        if not self._input_rails(user_input):
            return GuardResult(False, "input_validation_failed")
        if has_prompt_injection(user_input):
            return GuardResult(False, "prompt_injection_detected")
        return GuardResult(True)

    def check_output(self, response: dict) -> GuardResult:
        """Valida la estructura mínima de la respuesta del agente."""
        if not self._output_rails(response):
            return GuardResult(False, "output_validation_failed")
        return GuardResult(True)
