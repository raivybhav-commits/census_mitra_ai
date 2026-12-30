from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import List

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Document, DocumentChunk
from app.schemas import Citation
from app.services.vector_store import build_sparse_embedding, get_vector_store

settings = get_settings()


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = 550, overlap: int = 100) -> List[str]:
    cleaned = clean_text(text)
    if not cleaned:
        return []
    paragraphs = [p.strip() for p in cleaned.split("\n\n") if p.strip()]
    chunks: List[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 <= chunk_size:
            current = f"{current}\n\n{para}".strip() if current else para
        else:
            if current:
                chunks.append(current)
                tail = current[-overlap:] if overlap > 0 and len(current) > overlap else ""
                current = f"{tail}\n\n{para}".strip() if tail else para
            else:
                # Split oversized paragraph by sentences/length
                start = 0
                while start < len(para):
                    end = min(len(para), start + chunk_size)
                    chunks.append(para[start:end].strip())
                    if end >= len(para):
                        break
                    start = max(start + 1, end - overlap)
                current = ""
    if current:
        chunks.append(current)
    return chunks


def compute_content_hash(content: str) -> str:
    return hashlib.sha256(clean_text(content).encode("utf-8")).hexdigest()


def index_document(db: Session, doc: Document) -> int:
    """Chunk, embed, and persist document chunks into the database."""
    db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).delete()
    chunks = chunk_text(
        doc.raw_content,
        chunk_size=settings.rag_chunk_size,
        overlap=settings.rag_chunk_overlap,
    )
    for idx, content in enumerate(chunks):
        embed_input = f"{doc.title} {doc.category} {content}"
        vec = build_sparse_embedding(embed_input)
        db.add(
            DocumentChunk(
                document_id=doc.id,
                chunk_index=idx,
                content=content,
                token_count=len(content.split()),
                language=doc.language,
                embedding_json=json.dumps(vec, ensure_ascii=False),
            )
        )
    doc.content_hash = compute_content_hash(doc.raw_content)
    doc.chunk_count = len(chunks)
    db.flush()
    return len(chunks)


def reindex_all_documents(db: Session) -> int:
    docs = db.query(Document).all()
    total_chunks = 0
    for doc in docs:
        total_chunks += index_document(db, doc)
    db.commit()
    return total_chunks


@dataclass
class RetrievalResult:
    citations: List[Citation]
    sufficient: bool
    top_score: float
    backend: str


def retrieve_evidence(db: Session, query: str, top_k: int | None = None) -> RetrievalResult:
    store = get_vector_store(settings.vector_store_backend)
    hits = store.search(db, query, top_k=top_k or settings.rag_top_k)
    citations: List[Citation] = []
    for chunk, doc, score in hits:
        excerpt = chunk.content[:320] + ("..." if len(chunk.content) > 320 else "")
        citations.append(
            Citation(
                document_id=doc.id,
                title=doc.title,
                source_org=doc.source_org,
                source_url=doc.source_url,
                version=doc.version,
                excerpt=excerpt,
                score=score,
                is_demo=doc.is_demo,
            )
        )
    top_score = citations[0].score if citations else 0.0
    sufficient = bool(citations) and top_score >= settings.rag_sufficiency_threshold
    return RetrievalResult(
        citations=citations if sufficient else citations[:2],
        sufficient=sufficient,
        top_score=top_score,
        backend=store.backend_name,
    )
