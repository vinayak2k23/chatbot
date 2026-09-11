"""chatbot/rag.py – Document loading, splitting, embedding, and retrieval.

Supported file types: PDF, TXT.
Embedding model: all-MiniLM-L6-v2 (local, no API key needed).
Vector store:    FAISS (in-memory; destroyed when the process exits).
"""

from __future__ import annotations

import io
from typing import Optional

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

import tempfile, os

# ── Lazy singleton: initialized on first upload, not at import time ───────────
_embeddings = None

# ── Active vector store (None until a document is uploaded) ──────────────────
_vector_store: Optional[FAISS] = None


def _get_embeddings():
    """Return (and lazily create) the HuggingFace embedding model."""
    global _embeddings
    if _embeddings is None:
        from langchain_huggingface import HuggingFaceEmbeddings
        _embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return _embeddings


def load_document(file_bytes: bytes, file_name: str) -> int:
    """Parse, split, embed, and index a document.

    Returns the number of chunks stored.
    Supports .pdf and .txt files.
    """
    global _vector_store

    ext = os.path.splitext(file_name)[1].lower()

    # Write to a temp file so loaders that need a path work correctly
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        if ext == ".pdf":
            loader = PyPDFLoader(tmp_path)
        elif ext == ".txt":
            loader = TextLoader(tmp_path, encoding="utf-8")
        else:
            raise ValueError(f"Unsupported file type: {ext}. Use PDF or TXT.")

        raw_docs = loader.load()
    finally:
        os.unlink(tmp_path)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks: list[Document] = splitter.split_documents(raw_docs)

    if not chunks:
        raise ValueError("Document appears to be empty after parsing.")

    _vector_store = FAISS.from_documents(chunks, _get_embeddings())
    return len(chunks)


def retrieve_context(query: str, k: int = 4) -> str:
    """Return top-k relevant chunks as a single formatted string.

    Returns an empty string if no document has been loaded.
    """
    if _vector_store is None:
        return ""

    docs = _vector_store.similarity_search(query, k=k)
    if not docs:
        return ""

    snippets = [f"[Chunk {i+1}]\n{d.page_content.strip()}" for i, d in enumerate(docs)]
    return "Reference material:\n" + "\n\n".join(snippets)


def has_document() -> bool:
    """Return True if a document is currently loaded."""
    return _vector_store is not None


def clear_rag() -> None:
    """Remove the active vector store."""
    global _vector_store
    _vector_store = None
