"""Guardarraíles de salida: validación de las respuestas del agente."""

VALID_SOURCE_KEYS = {"id", "score", "metadata"}


def _valid_sources(response: dict) -> bool:
    """Valida que `sources` sea una lista de objetos con las claves esperadas."""
    sources = response.get("sources", [])
    if not isinstance(sources, list):
        return False
    for source in sources:
        if not isinstance(source, dict):
            return False
        if "id" not in source or "score" not in source:
            return False
        if not isinstance(source.get("score", 0.0), (int, float)):
            return False
    return True


def validate_agent_output(response: dict) -> bool:
    """Valida la estructura mínima de la respuesta del agente.

    Exige un campo "answer" de tipo str no vacío y, si la respuesta declara
    fuentes, que sean una lista de objetos con la estructura esperada.
    """
    if not isinstance(response, dict):
        return False
    answer = response.get("answer")
    if not (isinstance(answer, str) and bool(answer.strip())):
        return False
    return _valid_sources(response)
