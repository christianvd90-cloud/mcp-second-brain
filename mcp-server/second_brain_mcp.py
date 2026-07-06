#!/usr/bin/env python3
"""
MCP Server: Second Brain
Expone búsqueda semántica sobre una base de conocimiento local (Markdown)
como herramienta nativa de Claude, vía Model Context Protocol.

Protocolo: MCP (Model Context Protocol) - JSON-RPC 2.0 sobre stdio
Sin dependencias externas (solo stdlib + scikit-learn)

Configurar en Claude Desktop:
~/Library/Application Support/Claude/claude_desktop_config.json
(ver claude_desktop_config.example.json en este repo)
"""

import sys
import json
import pickle
from pathlib import Path

# ─── Paths del Second Brain ───────────────────────────────────────
# Ajusta BRAIN_DIR si tu base de conocimiento vive en otro lugar.
BRAIN_DIR = Path.home() / "second-brain"
INDEX_DIR = BRAIN_DIR / ".second-brain" / "index"
INDEX_FILE = INDEX_DIR / "metadata.json"
VECTORIZER_FILE = INDEX_DIR / "vectorizer.pkl"
TFIDF_FILE = INDEX_DIR / "tfidf_matrix.pkl"
TEXTS_FILE = INDEX_DIR / "texts.pkl"

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "second-brain"
SERVER_VERSION = "1.0.0"

# ─── Búsqueda TF-IDF ──────────────────────────────────────────────

def search_brain(query: str, max_results: int = 5) -> str:
    """Busca en el Second Brain y devuelve contexto formateado."""
    try:
        from sklearn.metrics.pairwise import cosine_similarity
        import numpy as np
    except ImportError:
        return "ERROR: scikit-learn no instalado. Ejecuta: pip3 install scikit-learn numpy"

    if not INDEX_FILE.exists():
        return (
            "ERROR: Índice del Second Brain no encontrado.\n"
            "Ejecuta: cd ~/second-brain && "
            "python3 .second-brain/scripts/build-index-tfidf.py"
        )

    try:
        with open(INDEX_FILE) as f:
            metadata = json.load(f)
        with open(VECTORIZER_FILE, 'rb') as f:
            vectorizer = pickle.load(f)
        with open(TFIDF_FILE, 'rb') as f:
            tfidf_matrix = pickle.load(f)
        with open(TEXTS_FILE, 'rb') as f:
            all_texts = pickle.load(f)
    except Exception as e:
        return f"ERROR cargando índice: {e}"

    try:
        query_vector = vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, tfidf_matrix)[0]
    except Exception as e:
        return f"ERROR en búsqueda: {e}"

    # Top K por similitud
    top_indices = np.argsort(similarities)[::-1][:max_results]

    results = []
    total_tokens = 0
    for idx in top_indices:
        score = float(similarities[idx])
        if score <= 0.0:
            continue
        doc_meta = metadata["documents"][idx]
        chunk_text = all_texts[idx]
        tokens = doc_meta["tokens"]
        total_tokens += tokens
        results.append(
            f"## {doc_meta['source_file']} (chunk {doc_meta['chunk_index']}) "
            f"[relevancia: {score:.3f}]\n\n{chunk_text}"
        )

    if not results:
        return f"No se encontraron documentos relevantes para: '{query}'"

    header = (
        f"# Contexto del Second Brain\n"
        f"Query: \"{query}\" | Documentos: {len(results)} | Tokens: ~{total_tokens}\n\n"
    )
    return header + "\n\n---\n\n".join(results)


def list_documents() -> str:
    """Lista todos los documentos indexados en el Second Brain."""
    if not INDEX_FILE.exists():
        return "ERROR: Índice no encontrado. Ejecuta build-index-tfidf.py primero."
    with open(INDEX_FILE) as f:
        metadata = json.load(f)
    sources = sorted(set(d["source_file"] for d in metadata["documents"]))
    stats = metadata.get("stats", {})
    lines = [f"# Documentos en el Second Brain ({len(sources)} archivos)\n"]
    for s in sources:
        chunks = sum(1 for d in metadata["documents"] if d["source_file"] == s)
        lines.append(f"- {s} ({chunks} chunks)")
    lines.append(f"\nTotal chunks: {stats.get('total_chunks', '?')} | "
                 f"Total tokens: {stats.get('total_tokens', '?')}")
    lines.append(f"Última indexación: {metadata.get('timestamp', '?')}")
    return "\n".join(lines)


# ─── Protocolo MCP (JSON-RPC 2.0 sobre stdio) ─────────────────────

TOOLS = [
    {
        "name": "search_second_brain",
        "description": (
            "Busca contexto en tu Second Brain local (base de conocimiento personal "
            "en Markdown, indexada con TF-IDF). "
            "Úsala antes de responder preguntas sobre proyectos, configuraciones, "
            "decisiones pasadas o lecciones aprendidas que vivan en esa base de conocimiento."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Términos de búsqueda (ej: 'nombre de parámetro', 'decisión de arquitectura')"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Máximo de fragmentos a devolver (default 5)",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "list_second_brain_docs",
        "description": (
            "Lista todos los documentos indexados en el Second Brain. "
            "Útil para saber qué conocimiento está disponible."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    }
]


def make_response(req_id, result):
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def make_error(req_id, code, message):
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def handle_request(req):
    method = req.get("method", "")
    req_id = req.get("id")
    params = req.get("params", {})

    if method == "initialize":
        return make_response(req_id, {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION}
        })

    if method == "notifications/initialized":
        return None  # notificación, sin respuesta

    if method == "tools/list":
        return make_response(req_id, {"tools": TOOLS})

    if method == "tools/call":
        tool_name = params.get("name")
        args = params.get("arguments", {}) or {}

        if tool_name == "search_second_brain":
            query = args.get("query", "")
            max_results = int(args.get("max_results", 5))
            text = search_brain(query, max_results)
        elif tool_name == "list_second_brain_docs":
            text = list_documents()
        else:
            return make_error(req_id, -32602, f"Tool desconocida: {tool_name}")

        return make_response(req_id, {
            "content": [{"type": "text", "text": text}],
            "isError": text.startswith("ERROR")
        })

    if method == "ping":
        return make_response(req_id, {})

    # Método no soportado
    if req_id is not None:
        return make_error(req_id, -32601, f"Método no soportado: {method}")
    return None


def main():
    """Loop principal: lee JSON-RPC por stdin línea a línea, responde por stdout."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        try:
            resp = handle_request(req)
        except Exception as e:
            resp = make_error(req.get("id"), -32603, f"Error interno: {e}")
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
