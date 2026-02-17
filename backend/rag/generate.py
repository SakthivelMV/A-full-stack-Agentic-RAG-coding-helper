
# backend/rag/generate.py
import httpx
from typing import List, Dict
import os

OLLAMA_BASE = os.getenv("OLLAMA_BASE", "http://localhost:11434")
GEN_URL = f"{OLLAMA_BASE}/api/generate"
GEN_MODEL = os.getenv("GEN_MODEL", "llama3")

SYSTEM_PROMPT = """You are a precise coding assistant.
Use ONLY the provided context chunks from the language manuals to answer.
Cite sources as [n] corresponding to the context list.
If information is not in the context, say you don't find it.
Be concise and focus on actionable code help.
"""

def build_context(chunks: List[Dict]) -> str:
    lines = []
    for i, c in enumerate(chunks, start=1):
        lines.append(
            f"[{i}] Title: {c['title']} | Lang: {c['language']} | Path: {c['source_path']}\n{c['content']}\n"
        )
    return "\n\n".join(lines)

def build_prompt(query: str, chunks: List[Dict], lang_label: str) -> str:
    ctx = build_context(chunks)
    user = f"""Language: {lang_label}
Question:
{query}

Context (use these chunks; cite as [n]):
{ctx}

Task: Answer strictly from context with short code examples if helpful.
Return: A helpful answer with citations like [1], [2]. If not found, say so.
"""
    prompt = f"<system>\n{SYSTEM_PROMPT}\n</system>\n\n<user>\n{user}\n</user>"
    return prompt

async def generate_answer(query: str, top_chunks: List[Dict], lang_label: str) -> str:
    prompt = build_prompt(query, top_chunks, lang_label)

    payload = {
        "model": GEN_MODEL,
        "prompt": prompt,
        "stream": False,            # non-streaming to simplify client
        "keep_alive": "24h",        # keep model warm to avoid cold starts
        "options": {
            "temperature": 0.2,
            "top_p": 0.9,
        },
    }

    # Increase timeout (first load can be slow). 300s = 5 minutes
    async with httpx.AsyncClient(timeout=300) as client:
        try:
            r = await client.post(GEN_URL, json=payload)
            r.raise_for_status()
            data = r.json()
            return data.get("response", "")
        except httpx.ReadTimeout:
            # Helpful error when Ollama is slow or not responding
            return "Generation timed out while contacting local Ollama. Please ensure `ollama serve` is running and the `llama3` model is pulled."
        except httpx.HTTPError as e:
            return f"Generation failed: {e}"
