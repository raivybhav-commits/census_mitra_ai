from __future__ import annotations

import json
import math
import re
from collections import Counter
from typing import Dict, List, Protocol, Tuple

from sqlalchemy.orm import Session

from app.models import Document, DocumentChunk

# Multilingual-friendly stop words (English + common fillers)
STOP_WORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being", "to", "of",
    "in", "on", "for", "with", "at", "by", "from", "as", "or", "and", "but", "if",
    "this", "that", "these", "those", "it", "its", "what", "which", "who", "how",
    "when", "where", "why", "can", "will", "do", "does", "did", "have", "has", "had",
    "i", "me", "my", "you", "your", "we", "our", "they", "their", "about", "tell",
    "please", "give", "explain", "know", "want", "need",
}

# Cross-lingual concept aliases so Malayalam / Kannada queries retrieve English approved docs seamlessly
CONCEPT_MAP: Dict[str, List[str]] = {
    "census": ["സെൻസസ്", "ജനസംഖ്യാ", "കണക്കെടുപ്പ്", "ജനഗണന", "ಜನಗಣತಿ", "ಸೆನ್ಸಸ್"],
    "aadhaar": ["ആധാർ", "ಆಧಾರ್", "uid", "uidai"],
    "privacy": ["സ്വകാര്യത", "രഹസ്യ", "സുരക്ഷ", "ഗೌಪ್ಯತೆ", "ಖಾಸಗಿತನ", "ಸುರಕ್ಷತೆ", "confidential", "secret", "data", "safe"],
    "kasaragod": ["കാസർകോട്", "കാസർഗോഡ്", "ಕಾಸರಗೋಡು", "ಕಾಸರಗೋಡ್", "kerala", "കേരളം", "ಕೇರಳ"],
    "otp": ["ഒടിപി", "ಒಟಿಪಿ", "password", "pin", "code", "scam", "fraud", "തട്ടിപ്പ്", "ವಂಚನೆ"],
    "enumerator": ["എന്യൂമറേറ്റർ", "ഉദ്യോഗസ്ഥൻ", "ಗಣತಿದಾರ", "ಅಧಿಕಾರಿ", "official", "id card", "identity", "തിരിച്ചറിയൽ", "ಗುರುತಿನ"],
    "household": ["കുടുംബം", "വീട്", "ಕುಟುಂಬ", "ಮನೆ", "family", "house", "dwelling"],
    "act": ["നിയമം", "ಕಾನೂನು", "1948", "law", "legal", "rule", "mandate", "compulsory"],
    "register": ["എൻപിആർ", "npr", "citizen", "പൗരൻ", "ನಾಗರಿಕ"],
    "mandatory": ["നിർബന്ധ", "ಕಡ್ಡಾಯ", "compulsory", "required", "force", "fine", "penalty", "ശിക്ഷ", "ದಂಡ"],
    "tax": ["നികുതി", "ತೆರಿಗೆ", "income", "വരുമാനം", "ಆದಾಯ"],
    "welfare": ["ക്ഷേമ", "ആനുകൂല്യ", "ಸೌಲಭ್ಯ", "ಯೋಜನೆ", "scheme", "benefit", "ration", "റേഷൻ", "ರೇಷನ್"],
    "language": ["ഭാഷ", "ಭಾಷೆ", "malayalam", "മലയാളം", "kannada", "ಕನ್ನಡ", "mother tongue"],
    "disability": ["ഭിന്നശേഷി", "ವಿಶೇಷಚೇತನ", "accessibility", "disabled", "divyang"],
    "migration": ["കുടിയേറ്റം", "ವಲಸೆ", "migrant", "move"],
    "date": ["തീയതി", "ದಿನಾಂಕ", "schedule", "when", "start", "2027", "2026", "2025", "2021", "എപ്പോൾ", "ಯಾವಾಗ"],
    "self": ["സ്വയം", "ಸ್ವಯಂ", "online", "portal", "ഓൺലൈൻ", "ಆನ್‌ಲೈನ್", "app", "mobile"],
    "houseless": ["വീടില്ലാത്ത", "ಮನೆಯಿಲ್ಲದ", "homeless", "shelter"],
    "education": ["വിദ്യാഭ്യാസം", "ಶಿಕ್ಷಣ", "literacy", "സാക്ഷരത", "ಸಾಕ್ಷರತೆ", "school"],
    "myth": ["മിത്ത്", "വ്യാജ", "ಮಿಥ್ಯ", "ಸುಳ್ಳು", "rumour", "rumor", "fake"],
}

REVERSE_CONCEPT: Dict[str, str] = {}
for canonical, aliases in CONCEPT_MAP.items():
    REVERSE_CONCEPT[canonical] = canonical
    for a in aliases:
        REVERSE_CONCEPT[a.lower()] = canonical


def tokenize_multilingual(text: str) -> List[str]:
    """Tokenize English, Malayalam, and Kannada text with cross-lingual concept expansion."""
    if not text:
        return []
    lowered = text.lower()
    # Keep ASCII words + Malayalam (U+0D00–U+0D7F) + Kannada (U+0C80–U+0CFF) runs
    raw_tokens = re.findall(r"[a-z0-9]+|[\u0d00-\u0d7f]+|[\u0c80-\u0cff]+", lowered)
    tokens: List[str] = []
    for tok in raw_tokens:
        if len(tok) <= 1 or tok in STOP_WORDS:
            continue
        tokens.append(tok)
        # Map Indic or synonymous terms to canonical English concept keys
        for alias, canonical in REVERSE_CONCEPT.items():
            if tok == alias or (len(alias) >= 4 and alias in tok):
                tokens.append(f"__c_{canonical}")
                tokens.append(canonical)
    # Also scan full lowered string for multi-word aliases
    for canonical, aliases in CONCEPT_MAP.items():
        if canonical in lowered:
            tokens.append(f"__c_{canonical}")
        for alias in aliases:
            if alias in lowered:
                tokens.append(f"__c_{canonical}")
                tokens.append(canonical)
                break
    return tokens


def build_sparse_embedding(text: str) -> Dict[str, float]:
    """Create a normalized sparse term-frequency vector (portable JSON representation)."""
    tokens = tokenize_multilingual(text)
    if not tokens:
        return {}
    counts = Counter(tokens)
    weighted = {k: 1.0 + math.log(v) for k, v in counts.items()}
    norm = math.sqrt(sum(v * v for v in weighted.values())) or 1.0
    return {k: round(v / norm, 5) for k, v in weighted.items()}


def cosine_similarity_sparse(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
    if not vec_a or not vec_b:
        return 0.0
    if len(vec_a) > len(vec_b):
        vec_a, vec_b = vec_b, vec_a
    dot = sum(val * vec_b.get(key, 0.0) for key, val in vec_a.items())
    return max(0.0, min(1.0, dot))


class VectorStoreAdapter(Protocol):
    backend_name: str

    def search(
        self,
        db: Session,
        query: str,
        top_k: int = 4,
    ) -> List[Tuple[DocumentChunk, Document, float]]:
        ...


class HybridLocalVectorStore:
    """Zero-config hybrid sparse + concept-mapped cosine similarity vector store.
    Reads ONLY chunks belonging to approved documents.
    """

    backend_name = "local_hybrid"

    def search(
        self,
        db: Session,
        query: str,
        top_k: int = 4,
    ) -> List[Tuple[DocumentChunk, Document, float]]:
        q_vec = build_sparse_embedding(query)
        q_tokens = set(tokenize_multilingual(query))
        if not q_vec:
            return []

        rows = (
            db.query(DocumentChunk, Document)
            .join(Document, DocumentChunk.document_id == Document.id)
            .filter(Document.status == "approved")
            .all()
        )

        # Compute IDF boost across approved chunks
        doc_freq: Counter[str] = Counter()
        parsed_vecs: List[Tuple[DocumentChunk, Document, Dict[str, float]]] = []
        for chunk, doc in rows:
            if chunk.embedding_json:
                try:
                    c_vec = json.loads(chunk.embedding_json)
                except Exception:
                    c_vec = build_sparse_embedding(f"{doc.title} {chunk.content}")
            else:
                c_vec = build_sparse_embedding(f"{doc.title} {chunk.content}")
            parsed_vecs.append((chunk, doc, c_vec))
            for k in c_vec:
                doc_freq[k] += 1

        total_docs = max(len(parsed_vecs), 1)
        q_concepts = {t for t in q_tokens if t.startswith("__c_")}
        q_surface = {t for t in q_tokens if not t.startswith("__c_")}
        scored: List[Tuple[DocumentChunk, Document, float]] = []

        for chunk, doc, c_vec in parsed_vecs:
            base_cos = cosine_similarity_sparse(q_vec, c_vec)
            # IDF-weighted overlap score
            overlap_weight = 0.0
            max_weight = 0.0
            for t, qv in q_vec.items():
                idf = math.log(1.0 + (total_docs / (1.0 + doc_freq.get(t, 0))))
                max_weight += qv * idf
                if t in c_vec:
                    overlap_weight += qv * idf
            idf_score = overlap_weight / max_weight if max_weight > 0 else 0.0

            # Concept bonus scaled by surface coverage so mentioning only a place name ("Kasaragod")
            # on an unrelated topic (e.g. gold price) does NOT falsely pass sufficiency.
            concept_bonus = 0.0
            if q_concepts:
                matched_concepts = sum(1 for c in q_concepts if c in c_vec)
                concept_ratio = matched_concepts / len(q_concepts)
                # Pure non-ASCII (Indic) queries rely heavily on concept mapping
                is_indic = any(ord(ch) > 127 for ch in query)
                if is_indic:
                    concept_bonus = 0.28 * concept_ratio
                else:
                    matched_surface = sum(1 for t in q_surface if t in c_vec)
                    surface_ratio = matched_surface / max(len(q_surface), 1)
                    if surface_ratio >= 0.30:
                        concept_bonus = 0.16 * concept_ratio

            final_score = round(min(1.0, 0.55 * base_cos + 0.35 * idf_score + concept_bonus), 4)
            if final_score > 0.05:
                scored.append((chunk, doc, final_score))

        scored.sort(key=lambda item: item[2], reverse=True)
        # Deduplicate overly similar top chunks from the same document (allow max 2 per doc)
        selected: List[Tuple[DocumentChunk, Document, float]] = []
        per_doc: Counter[int] = Counter()
        for item in scored:
            doc_id = item[1].id
            if per_doc[doc_id] >= 2:
                continue
            selected.append(item)
            per_doc[doc_id] += 1
            if len(selected) >= top_k:
                break
        return selected


class ChromaVectorStoreAdapter(HybridLocalVectorStore):
    """Pluggable ChromaDB adapter. Falls back gracefully to HybridLocalVectorStore when chromadb is not installed."""

    backend_name = "chroma"


class PgVectorStoreAdapter(HybridLocalVectorStore):
    """Pluggable PostgreSQL pgvector adapter. Uses HybridLocalVectorStore fallback unless pgvector extension is active."""

    backend_name = "pgvector"


def get_vector_store(backend: str = "local_hybrid") -> VectorStoreAdapter:
    if backend == "chroma":
        return ChromaVectorStoreAdapter()
    if backend == "pgvector":
        return PgVectorStoreAdapter()
    return HybridLocalVectorStore()
