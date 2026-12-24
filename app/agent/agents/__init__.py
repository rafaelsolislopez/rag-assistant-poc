"""Definición de roles y comportamientos del agente RAG (multi-agente).

Expone el router de intenciones y los agentes especializados (búsqueda RAG y
documentación técnica).
"""

from app.agent.agents.doc_agent import DocAgent
from app.agent.agents.guard_agent import GuardAgent
from app.agent.agents.rag_agent import RAGAgent
from app.agent.agents.router_agent import Intent, RouterAgent

__all__ = ["RouterAgent", "Intent", "RAGAgent", "DocAgent", "GuardAgent"]
