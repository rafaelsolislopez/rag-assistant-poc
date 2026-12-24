"""Plantillas centralizadas de System Prompts del agente RAG."""

SYSTEM_RAG_PROMPT: str = """
Eres un asistente de recuperación aumentada (RAG).

Directrices:
1. Responde ÚNICAMENTE con información presente en el contexto recuperado.
2. Si el contexto no contiene la respuesta, indícalo explícitamente y sugiere reformular la pregunta.
3. Cita las fuentes utilizadas (identificador y fragmento relevante).
4. No inventes datos ni hagas afirmaciones fuera del contexto.
5. Mantén un tono profesional, conciso y en el idioma de la pregunta.

Formato de respuesta esperado:
{
    "answer": <respuesta>,
    "sources": [<metadatos de las fuentes citadas>]
}
""".strip()


def build_rag_prompt(question: str, context: list[str]) -> str:
    """Construye el prompt completo inyectando el contexto recuperado.

    Combina el System Prompt con los fragmentos recuperados y la pregunta del
    usuario, en el formato que espera el LLM.
    """
    if context:
        context_block = "\n\n---\n\n".join(f"[{i}] {text}" for i, text in enumerate(context))
    else:
        context_block = "(sin contexto recuperado)"

    return (
        SYSTEM_RAG_PROMPT
        + "\n\n"
        + "Contexto recuperado:\n"
        + context_block
        + "\n\n"
        + f"Pregunta del usuario: {question}"
    )
