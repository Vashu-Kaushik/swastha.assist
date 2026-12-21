from __future__ import annotations

import math
import re
from collections import Counter
from typing import List

from sqlalchemy.orm import Session

from app.models.entities import KnowledgeDocument

TOKEN_RE = re.compile(r"[a-zA-Z0-9\u0900-\u097F]{2,}")
STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "have", "has", "how", "what", "when", "where", "which", "can", "you", "your",
    "about", "into", "more", "some", "very", "also", "does", "should", "would",
}


def _tokenize(text: str) -> List[str]:
    return [t.lower() for t in TOKEN_RE.findall(text) if t.lower() not in STOP_WORDS]


def _clean_excerpt(text: str, limit: int = 380) -> str:
    cleaned = text.replace("**", "").replace("*", "").strip()
    if len(cleaned) <= limit:
        return cleaned
    cut = cleaned[:limit].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def retrieve_relevant_knowledge(db: Session, query: str, top_k: int = 4) -> List[dict]:
    """Retrieve grounded knowledge chunks using cosine similarity over token vectors.
    Production PostgreSQL deployments can swap this seamlessly with pgvector HNSW search
    defined in database/migrations/001_supabase_rls_and_pgvector.sql.
    """
    docs = db.query(KnowledgeDocument).all()
    if not docs:
        return []

    q_tokens = _tokenize(query)
    if not q_tokens:
        return []

    q_counts = Counter(q_tokens)
    q_norm = math.sqrt(sum(v * v for v in q_counts.values())) or 1.0

    scored: List[tuple[float, KnowledgeDocument]] = []
    for doc in docs:
        doc_tokens = _tokenize(f"{doc.title} {doc.category} {doc.content}")
        if not doc_tokens:
            continue
        d_counts = Counter(doc_tokens)
        d_norm = math.sqrt(sum(v * v for v in d_counts.values())) or 1.0
        dot = sum(q_counts[t] * d_counts.get(t, 0) for t in q_counts)
        score = dot / (q_norm * d_norm)
        if score > 0.04:
            scored.append((score, doc))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [
        {
            "id": d.id,
            "title": d.title,
            "category": d.category,
            "source_org": d.source_org,
            "source_url": d.source_url,
            "review_status": d.review_status,
            "excerpt": _clean_excerpt(d.content, 380),
            "relevance": round(s, 3),
        }
        for s, d in scored[:top_k]
    ]
