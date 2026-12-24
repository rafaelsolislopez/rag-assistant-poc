"""Aplicación Frontend en Streamlit del RAG Assistant PoC.

Proporciona tres paneles:
1. Chat interactivo con el endpoint `/api/v1/query` (con streaming SSE).
2. Subida de documentos al endpoint `/api/v1/documents/ingest`.
3. Consulta de la documentación técnica generada por el `DocumentationSkill`.

La URL de la API se configura con la variable de entorno `API_URL`.
"""

from __future__ import annotations

import json
import os

import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(page_title="RAG Assistant PoC", page_icon="\U0001f916", layout="wide")

st.sidebar.title("RAG Assistant PoC")
st.sidebar.caption(f"API: {API_URL}")
page = st.sidebar.radio(
    "Navegación",
    ["\U0001f4ac Chat", "\U0001f4e4 Subir documentos", "\U0001f4da Documentación técnica"],
)


def stream_tokens(question: str):
    """Generador que extrae los tokens (`delta`) del flujo SSE de la API."""
    url = f"{API_URL}/api/v1/query"
    with requests.post(
        url, json={"question": question, "stream": True}, stream=True, timeout=120
    ) as response:
        response.raise_for_status()
        event = None
        data_lines: list[str] = []
        for raw in response.iter_lines(decode_unicode=True):
            if not raw:
                if event == "delta" and data_lines:
                    try:
                        yield json.loads("\n".join(data_lines))
                    except json.JSONDecodeError:
                        pass
                event = None
                data_lines = []
                continue
            if raw.startswith("event:"):
                event = raw[len("event:") :].strip()
            elif raw.startswith("data:"):
                data_lines.append(raw[len("data:") :].strip())


if page.startswith("\U0001f4ac"):
    st.header("Chat RAG")
    st.caption("La respuesta se muestra en streaming (Server-Sent Events).")

    question = st.chat_input("Escribe tu pregunta...")
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            try:
                st.write_stream(stream_tokens(question))
            except requests.HTTPError as exc:
                st.error(f"Error de conexión con la API: {exc}")

elif page.startswith("\U0001f4e4"):
    st.header("Subir documentos")
    st.caption("Indexa documentos PDF/TXT/MD en el vector store (ChromaDB).")

    uploaded = st.file_uploader("Selecciona un archivo", type=["pdf", "txt", "md"])
    if uploaded is not None and st.button("Indexar documento"):
        files = {"file": (uploaded.name, uploaded.getvalue())}
        with st.spinner("Indexando y generando embeddings..."):
            try:
                response = requests.post(
                    f"{API_URL}/api/v1/documents/ingest", files=files, timeout=120
                )
                response.raise_for_status()
                data = response.json()
                st.success(
                    f"Documento '{data['filename']}' indexado en "
                    f"{data['chunks']} fragmentos (id={data['document_id']})."
                )
            except requests.HTTPError as exc:
                st.error(f"Error: {exc}")

else:
    st.header("Documentación técnica")
    st.caption("Generada por el DocumentationSkill (Markdown y diagramas Mermaid).")

    kinds = {
        "index": "Índice",
        "class_diagram": "Diagrama de clases (Mermaid)",
        "sequence_diagram": "Diagrama de secuencia (Mermaid)",
        "user_manual": "Manual de usuario",
        "architecture_manual": "Manual de arquitectura y técnico",
        "testing_manual": "Manual de testing",
        "security_manual": "Manual de seguridad y gobernanza",
        "all": "Documentación completa",
    }
    choice = st.selectbox(
        "Selecciona un documento", list(kinds.keys()), format_func=lambda k: kinds[k]
    )

    if st.button("Generar"):
        with st.spinner("Generando documentación..."):
            try:
                response = requests.get(f"{API_URL}/api/v1/documentation/{choice}", timeout=60)
                response.raise_for_status()
                data = response.json()
                st.subheader(data["title"])
                if data["kind"] in ("class_diagram", "sequence_diagram"):
                    st.code(data["content"], language="mermaid")
                else:
                    st.markdown(data["content"])
            except requests.HTTPError as exc:
                st.error(f"Error: {exc}")
