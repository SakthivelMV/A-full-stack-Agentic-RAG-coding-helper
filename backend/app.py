# backend/app.py
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from rag.agent import answer_query
from rag.index import ensure_indices

MAX_QUERY_CHARS = 2000

app = FastAPI(title="Agentic RAG Coding Helper (Ollama)")

# Rate limiting: 60 requests/min per IP globally
limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])  # global default
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS for Next.js dev (adjust for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await ensure_indices()

@app.get("/health")
@limiter.limit("30/minute")
async def health(request: Request):
    return {"status": "ok"}

@app.post("/ask")
@limiter.limit("20/minute")
async def ask(request: Request):
    payload = await request.json()
    query = (payload.get("query") or "").strip()
    top_k = int(payload.get("top_k", 8))
    lang = (payload.get("lang") or "auto").lower()  # 'python'|'javascript'|'java'|'auto'

    if not query:
        raise HTTPException(status_code=400, detail="Query is required.")
    if len(query) > MAX_QUERY_CHARS:
        raise HTTPException(status_code=400, detail=f"Query exceeds {MAX_QUERY_CHARS} characters.")
    if lang not in {"python", "javascript", "java", "auto"}:
        raise HTTPException(status_code=400, detail="Invalid language. Use 'python', 'javascript', 'java', or 'auto'.")

    return await answer_query(query=query, top_k=top_k, lang=lang)
