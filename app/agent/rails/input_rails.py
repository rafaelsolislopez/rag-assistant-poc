"""Guardarraíles de entrada: sanitización y protección anti prompt-injection."""


def validate_user_input(text: str) -> bool:
    """Marcador: comprueba que la entrada del usuario es segura antes del LLM.

    Pendiente de implementar: sanitización completa y detección de prompt
    injection. Por ahora rechaza únicamente entradas vacías o en blanco.
    """
    return isinstance(text, str) and bool(text.strip())
