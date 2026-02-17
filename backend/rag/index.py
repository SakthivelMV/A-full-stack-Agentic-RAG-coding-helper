# backend/rag/index.py
import json
from pathlib import Path
from typing import List, Dict
import faiss
import numpy as np

from .ingest import load_manual
from .embed import embed_texts, EMBED_DIM

INDEX_DIR = Path("faiss_index")
META_DIR = INDEX_DIR / "meta"

_index_map = {"python": None, "javascript": None, "java": None}
_meta_map: Dict[str, List[Dict]] = {"python": [], "javascript": [], "java": []}

LANG_DIR = {
    "python": Path("data/manuals/python"),
    "javascript": Path("data/manuals/javascript"),
    "java": Path("data/manuals/java"),
}

async def _build_index_for(lang: str, chunks: List[Dict]):
    META_DIR.mkdir(parents=True, exist_ok=True)
    texts = [c["content"] for c in chunks]
    X = await embed_texts(texts)
    # cosine via inner product on L2-normalized vectors
    faiss.normalize_L2(X)
    index = faiss.IndexFlatIP(EMBED_DIM)
    index.add(X)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_DIR / f"index_{lang}.faiss"))
    (META_DIR / f"meta_{lang}.json").write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")

async def ensure_indices():
    global _index_map, _meta_map
    for lang, folder in LANG_DIR.items():
        idx_path = INDEX_DIR / f"index_{lang}.faiss"
        meta_path = META_DIR / f"meta_{lang}.json"
        if idx_path.exists() and meta_path.exists():
            _index_map[lang] = faiss.read_index(str(idx_path))
            _meta_map[lang] = json.loads(meta_path.read_text(encoding="utf-8"))
            continue
        chunks = load_manual(folder)
        if not chunks:
            empty = [{"content": "", "source_path": "", "title": f"Empty {lang}", "language": lang}]
            await _build_index_for(lang, empty)
        else:
            await _build_index_for(lang, chunks)
        _index_map[lang] = faiss.read_index(str(idx_path))
        _meta_map[lang] = json.loads(meta_path.read_text(encoding="utf-8"))

async def search(lang: str, query: str, k: int = 24) -> List[Dict]:
    global _index_map, _meta_map
    if _index_map[lang] is None:
        await ensure_indices()
    qv = await embed_texts([query])
    qv = qv.astype(np.float32)
    faiss.normalize_L2(qv)
    D, I = _index_map[lang].search(qv, k)
    results: List[Dict] = []
    for idx, score in zip(I[0], D[0]):
        hit = dict(_meta_map[lang][idx])
        hit["score"] = float(score)
        results.append(hit)
    return results
