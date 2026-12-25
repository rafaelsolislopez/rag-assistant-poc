"""Aplicación Frontend en Streamlit del RAG Assistant PoC.

Proporciona tres paneles:
1. Chat interactivo con el endpoint `/api/v1/query` (con streaming SSE).
2. Subida de documentos al endpoint `/api/v1/documents/ingest`.
3. Consulta de la documentación técnica generada por el `DocumentationSkill`,
   incluido el visor de diagramas Mermaid (renderizado en el navegador).

La URL de la API se configura con la variable de entorno `API_URL`.
"""

from __future__ import annotations

import json
import os

import requests
import streamlit as st
import streamlit.components.v1 as components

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


def _extract_mermaid_code(content: str) -> str:
    """Extrae el bloque Mermaid de un contenido Markdown con fences."""
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("classDiagram") or stripped.startswith("sequenceDiagram"):
            return content
    start = content.find("```mermaid")
    if start == -1:
        return ""
    end = content.find("```", start + len("```mermaid"))
    return content[start + len("```mermaid") : end].strip() if end != -1 else content


def render_mermaid(code: str) -> None:
    """Renderiza un diagrama Mermaid en el navegador vía HTML + mermaid.js."""
    html = f"""
    <html><body>
      <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
      <script>
        const code = {json.dumps(code)};
        const el = document.createElement('div');
        el.className = 'mermaid';
        el.textContent = code;
        document.body.appendChild(el);
        mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
        mermaid.run();
      </script>
    </body></html>
    """
    components.html(html, height=520, scrolling=True)


if page.startswith("\U0001f4ac"):
    st.header("Chat RAG")
    st.caption("La respuesta se muestra en streaming (Server-Sent Events).")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    question = st.chat_input("Escribe tu pregunta...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            try:
                streamed = st.write_stream(stream_tokens(question))
                st.session_state.messages.append({"role": "assistant", "content": streamed})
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
        "governance_manual": "Manual de gobernanza agéntica",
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
                    st.caption("Diagrama Mermaid renderizado:")
                    render_mermaid(_extract_mermaid_code(data["content"]))
                    with st.expander("Ver código fuente Mermaid"):
                        st.code(data["content"], language="mermaid")
                else:
                    st.markdown(data["content"])
            except requests.HTTPError as exc:
                st.error(f"Error: {exc}")
