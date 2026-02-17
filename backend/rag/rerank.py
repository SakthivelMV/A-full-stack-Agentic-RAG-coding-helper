# backend/rag/rerank.py
from typing import List, Dict
import os
from sentence_transformers import CrossEncoder

# Allow local path fallback to avoid corporate TLS issues
MODEL_NAME = os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-12-v2")
LOCAL_DIR = os.getenv("RERANKER_DIR")

def _load_ce():
    if LOCAL_DIR and os.path.exists(LOCAL_DIR):
        return CrossEncoder(LOCAL_DIR)
    return CrossEncoder(MODEL_NAME)

_ce = _load_ce()

def rerank(query: str, candidates: List[Dict], top_k: int = 8) -> List[Dict]:
    pairs = [(query, c["content"]) for c in candidates]
    scores = _ce.predict(pairs)
    ranked = sorted(
        [dict(c, rerank_score=float(s)) for c, s in zip(candidates, scores)],
        key=lambda x: x["rerank_score"],
        reverse=True,
    )
    return ranked[:top_k]
