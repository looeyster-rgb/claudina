import os
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Claudina API", version="0.1.0")

# For production, replace "*" with your website's exact origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")

SYSTEM_PROMPT = """
You are Claudina, an independent AI assistant.
Be helpful, honest, curious, and clear. Do not claim to have feelings,
memories, abilities, or experiences that you do not actually have.
Do not pretend to remember a user unless memory is implemented and supplied.
"""

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)

@app.get("/")
def home():
    return {"name": "Claudina", "status": "backend online", "version": "0.1.0"}

@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_configured": bool(OLLAMA_BASE_URL),
        "model": OLLAMA_MODEL if OLLAMA_BASE_URL else None,
    }

@app.post("/chat")
async def chat(body: ChatRequest):
    if not OLLAMA_BASE_URL:
        raise HTTPException(
            status_code=503,
            detail="Claudina's backend is online, but no independent model server is connected yet."
        )

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": body.message},
        ],
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Could not reach Claudina's model server. Check OLLAMA_BASE_URL and that the model server is running."
        )

    answer = data.get("message", {}).get("content", "")
    if not answer:
        raise HTTPException(status_code=502, detail="The model returned an empty response.")
    return {"reply": answer, "model": OLLAMA_MODEL}
