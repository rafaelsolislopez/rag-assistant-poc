"""Plantillas centralizadas de System Prompts (cargadas desde `prompts.yaml`).

El prompt principal del agente RAG se define en `prompts.yaml` y se renderiza a
través del loader (Pydantic v2). `SYSTEM_RAG_PROMPT` y `build_rag_prompt` se
mantienen como puntos de acceso estables para la capa agéntica.
"""

from app.agent.prompts.loader import get_prompt_loader

SYSTEM_RAG_PROMPT: str = get_prompt_loader().render_system_prompt("system_rag")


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
