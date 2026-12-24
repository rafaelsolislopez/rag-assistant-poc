"""Guardarraíles de salida: validación de las respuestas del agente."""


def validate_agent_output(response: dict) -> bool:
    """Marcador: valida la estructura mínima de la respuesta del agente.

    Pendiente de implementar: validación estricta contra esquemas Pydantic.
    Por ahora exige un campo "answer" de tipo str no vacío.
    """
    if not isinstance(response, dict):
        return False
    answer = response.get("answer")
    return isinstance(answer, str) and bool(answer.strip())
