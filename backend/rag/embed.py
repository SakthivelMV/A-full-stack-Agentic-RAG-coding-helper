# backend/rag/embed.py
import httpx
import numpy as np
from typing import List
import os

# Use Ollama embeddings API (/api/embed for batch, /api/embeddings for single)
OLLAMA_BASE = os.getenv("OLLAMA_BASE", "http://localhost:11434")
EMBED_URL_BATCH = f"{OLLAMA_BASE}/api/embed"
EMBED_URL_SINGLE = f"{OLLAMA_BASE}/api/embeddings"
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")  # recommended embedding model
EMBED_DIM = int(os.getenv("EMBED_DIM", "768"))

async def embed_texts(texts: List[str]) -> np.ndarray:
    """Batch embed via /api/embed (preferred). Fallback to per-text /api/embeddings."""
    async with httpx.AsyncClient(timeout=60) as client:
        try:
            r = await client.post(EMBED_URL_BATCH, json={"model": EMBED_MODEL, "input": texts})
            r.raise_for_status()
            data = r.json()  # {'embeddings': [[...], [...]]}
            vectors = data.get("embeddings", [])
        except Exception:
            # fallback: single endpoint
            vectors = []
            for t in texts:
                rs = await client.post(EMBED_URL_SINGLE, json={"model": EMBED_MODEL, "prompt": t})
                rs.raise_for_status()
                vs = rs.json().get("embedding")
                vectors.append(vs)
    X = np.array(vectors, dtype=np.float32)
    if X.shape[1] != EMBED_DIM:
        # Warn but continue; some models may produce different dims if configured
        pass
    return X
