# Agentic RAG Coding Helper (Ollama embeddings + FAISS + Cross-Encoder)

A full-stack **Agentic RAG** coding helper:

- **Backend**: Python + FastAPI
- **Frontend**: Next.js (excellent UI)
- **Manuals**: language-specific folders: `python/`, `javascript/`, `java/`
- **Vector Store**: FAISS (cosine via inner product on L2-normalized vectors)
- **Retrieval**: local **Ollama** embeddings (via `/api/embed` or `/api/embeddings`) using an embedding model like **`nomic-embed-text`** (dim=768) — no cloud calls. 
- **Re-ranking**: Sentence-Transformers CrossEncoder (`ms-marco-MiniLM-L-12-v2`) on top-k
- **Generation**: local **Ollama** (`llama3`) for grounded answers with citations
- **Caching**: exact query-hash cache (key includes query, top_k, lang)
- **Security**: SlowAPI rate limiting + input length validation
- **Source titles**: page/file titles stored and cited

## Why these components
- **Ollama Embeddings API**: Ollama provides dedicated embeddings endpoints (`/api/embed` for batch, `/api/embeddings` for single) and a registry of optimized embedding models like `nomic-embed-text`. This makes local semantic search practical and private. citeturn17search8turn17search14
- **Cross-Encoder re-ranking**: After dense retrieval, re-ranking with MS MARCO MiniLM variants is a well-established way to improve precision on the final context window. citeturn1search14turn1search17

## Project Layout
```
backend/
  app.py                 # FastAPI, CORS, rate limit, input length validation
  requirements.txt
  data/manuals/
    python/              # put Python manual files (.py/.md)
    javascript/          # put JS/TS manual files (.js/.ts/.jsx/.tsx/.md)
    java/                # put Java manual files (.java/.md)
  faiss_index/           # index_{lang}.faiss + meta/meta_{lang}.json
  rag/
    ingest.py            # load & chunk per manual folder
    embed.py             # Ollama embeddings client (/api/embed)
    index.py             # per-language FAISS index + metadata
    rerank.py            # Cross-Encoder top-k reranker
    cache.py             # query-hash cache
    generate.py          # Ollama generator with citations
    agent.py             # auto-detect language, retrieve → rerank → generate
coding-helper/
  app/page.tsx           # excellent UI with language selector + auto detect
  lib/api.ts             # calls /ask
  styles/global.css      # dark UI theme
```

## Runbook
1) **Ollama (embeddings + generation)** — start local server and pull models:
```bash
ollama serve
ollama pull nomic-embed-text   # embeddings (768-dim)
ollama pull llama3             # generation
```
Test embeddings quickly:
```bash
curl -X POST http://localhost:11434/api/embed \
  -H "Content-Type: application/json" \
  -d '{"model":"nomic-embed-text","input":["Hello","World"]}'
```
(Alternatively use `/api/embeddings` for a single string.)

2) Backend
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate
pip install -r requirements.txt
$env:RERANKER_DIR = "C:\Users\s.muthukumarasamy\Downloads\agentic-rag-ollama\backend\ms-marco-MiniLM-L-12-v2"
uvicorn app:app --reload --port 8000
```
curl.exe http://localhost:11434/api/tags


3) Frontend
```bash
cd ../coding-helper
npm install
npm run dev
```
Open `http://localhost:3000` and query the manuals. Use the language selector or leave **Auto** to detect.

## What makes this RAG Agentic?
1.Tool-aware planning: the agent "auto-detects language" from the user’s query and selects the "right manual index" (Python, JavaScript, or Java) before retrieving.
2. "Multi-step reasoning": it performs "dense retrieval → cross-encoder re-ranking → grounded generation" with citations, ensuring accurate and traceable answers.
3. "Adaptive controls": the agent enforces "rate limits" and "input length validation", and uses "caching" to optimize repeated queries.
4."Actionable outputs": the generator is guided to produce "concise, code-focused responses" with explicit "source citations", making it easy to verify and act on.

## Re-indexing & maintenance
- Add or edit manual files under `backend/data/manuals/{python|javascript|java}`.
- Delete `backend/faiss_index/index_{lang}.faiss` and `backend/faiss_index/meta/meta_{lang}.json` to rebuild.
- If you change the embedding model, update `EMBED_MODEL` (env var) and **embedding dimension** in `rag/embed.py`.

## Security notes
- Rate limiting defaults: 60/min globally; adjust in `backend/app.py`.
- Input validation: `/ask` rejects empty queries and those exceeding 2000 chars.
- In production, back SlowAPI with Redis and restrict CORS to your domain.
