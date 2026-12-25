"""Trazabilidad de tokens y control de costes del agente.

Proporciona estimaciones deterministas de consumo de tokens (aproximación 4
caracteres ≈ 1 token) que permiten auditar el coste de cada petición en los
response payloads y en la documentación de gobernanza agéntica.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class TokenUsage:
    """Consumo estimado de tokens de una petición al LLM."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    def to_dict(self) -> dict:
        """Devuelve el uso como diccionario serializable."""
        return asdict(self)


def estimate_tokens(text: str) -> int:
    """Estima tokens de un texto (aprox. 4 caracteres por token, mínimo 0)."""
    if not text:
        return 0
    return max(1, len(text) // 4)


def compute_usage(prompt: str, completion: str) -> TokenUsage:
    """Devuelve el uso de tokens estimado para un par prompt/respuesta."""
    prompt_tokens = estimate_tokens(prompt)
    completion_tokens = estimate_tokens(completion)
    return TokenUsage(
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=prompt_tokens + completion_tokens,
    )
