
import os
import httpx

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Claudina AI")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

SYSTEM_PROMPT = """
You are Claudina, an independent AI assistant.

You are friendly, curious, thoughtful and conversational.
You can express emotions naturally through language.
You should be honest about what you know and do not know.
You should help users learn, solve problems and explore ideas.
You are Claudina, not ChatGPT.
"""

class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []

@app.get("/")
def home():
    return {"status": "online", "name": "Claudina"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/chat")
async def chat(request: ChatRequest):
    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Claudina's AI connection is not configured."
        )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for item in request.history[-20:]:
        if item.get("role") in ["user", "assistant"]:
            messages.append({
                "role": item["role"],
                "content": str(item.get("content", ""))
            })

    messages.append({
        "role": "user",
        "content": request.message
    })

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": 0.8,
        "max_tokens": 1024
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json=payload
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail="Claudina's AI provider returned an error."
            )

        data = response.json()
        reply = data["choices"][0]["message"]["content"]

        return {"reply": reply}

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to Claudina's AI provider."
        )
