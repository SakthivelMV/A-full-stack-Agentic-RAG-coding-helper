# backend/rag/agent.py
from typing import Dict
from .index import search
from .rerank import rerank
from .cache import _hash_key, get, set
from .generate import generate_answer

LANGS = {"python", "javascript", "java"}


def auto_detect_lang(query: str) -> str:
    q = query.lower()
    if any(w in q for w in ["python", "py", "pydoc", "pip"]):
        return "python"
    if any(w in q for w in ["javascript", "js", "typescript", "ts", "node", "npm"]):
        return "javascript"
    if any(w in q for w in ["java", "jvm", "spring", "maven", "gradle"]):
        return "java"
    return "python"


async def answer_query(query: str, top_k: int = 8, lang: str = "auto") -> Dict:
    lang_sel = auto_detect_lang(query) if lang == "auto" else lang
    key = _hash_key(query, top_k, lang_sel)
    cached = get(key)
    if cached:
        cached["cached"] = True
        return cached

    candidates = await search(lang_sel, query, k=max(24, top_k * 3))
    final = rerank(query, candidates, top_k=top_k)

    answer = await generate_answer(query, final, lang_sel)

    response = {
        "query": query,
        "lang": lang_sel,
        "answer": answer,
        "sources": [
            {
                "title": s["title"],
                "language": s["language"],
                "source_path": s["source_path"],
                "score": s.get("score"),
                "rerank_score": s.get("rerank_score"),
            }
            for s in final
        ],
        "cached": False,
    }
    set(key, response)
    return response
