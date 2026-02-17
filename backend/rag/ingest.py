# backend/rag/ingest.py
from pathlib import Path
from typing import List, Dict
import re

SUPPORTED = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "javascript",
    ".jsx": "javascript",
    ".tsx": "javascript",
    ".java": "java",
    ".md": "markdown",
}


def guess_title(text: str, fallback: str, lang: str) -> str:
    if lang == "python":
        m = re.search(r"^[\s\n]*\"\"\"(.*?)\"\"\"", text, flags=re.S)
        if m:
            title = m.group(1).strip().splitlines()[0]
            if title:
                return title[:120]
    elif lang in {"javascript", "java"}:
        m = re.search(r"/\*\*?(.*?)\*/", text, flags=re.S)
        if m:
            first = m.group(1).strip().splitlines()
            for line in first:
                s = re.sub(r"^\s*[*]\s?", "", line).strip()
                if s:
                    return s[:120]
    elif lang == "markdown":
        m = re.search(r"^#\s+(.+)$", text, flags=re.M)
        if m:
            return m.group(1).strip()[:120]
    # Fallback: first non-empty line
    for line in text.splitlines():
        s = line.strip()
        if s:
            return s[:120]
    return fallback


def chunk_text(text: str, lang: str, max_chars: int = 1600, overlap: int = 200) -> List[str]:
    chunks = []
    i = 0
    L = len(text)
    while i < L:
        end = min(L, i + max_chars)
        chunks.append(text[i:end])
        if end == L:
            break
        i = max(i + max_chars - overlap, i + 1)
    return chunks


def load_manual(root: Path) -> List[Dict]:
    docs: List[Dict] = []
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in SUPPORTED:
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            lang = SUPPORTED[path.suffix.lower()]
            title = guess_title(text, fallback=path.name, lang=lang)
            for ch in chunk_text(text, lang):
                docs.append({
                    "content": ch,
                    "source_path": str(path),
                    "title": title,
                    "language": lang,
                })
    return docs
