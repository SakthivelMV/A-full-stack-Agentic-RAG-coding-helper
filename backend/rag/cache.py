# backend/rag/cache.py
import hashlib
import json
import time
from typing import Optional, Dict

CACHE: Dict[str, Dict] = {}
TTL_SECONDS = 60 * 10  # 10 minutes


def _hash_key(query: str, top_k: int, lang: str, index_version: str = "v1", reranker: str = "msmarco-L12-v2") -> str:
    normalized = query.strip().lower()
    payload = json.dumps({"q": normalized, "k": top_k, "lang": lang, "idx": index_version, "rr": reranker}, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def get(key: str) -> Optional[Dict]:
    item = CACHE.get(key)
    if not item:
        return None
    if time.time() - item["ts"] > TTL_SECONDS:
        CACHE.pop(key, None)
        return None
    return item["value"]


def set(key: str, value: Dict):
    CACHE[key] = {"value": value, "ts": time.time()}
