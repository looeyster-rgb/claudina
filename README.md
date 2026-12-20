# Claudina starter backend

This is the first deployable backend for Claudina. It does **not** use ChatGPT or the OpenAI API.

## Deploy on Render

1. Upload these files to the root of your `claudina-ai` GitHub repository.
2. In Render, create a **New + → Web Service** and connect that repository.
3. Render should detect `render.yaml`. If it asks, use:
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Deploy. Open `/health` on the deployed service to check it.

## Connect an independent model later

The Render web service is only the API/backend. It does not have enough guaranteed RAM/GPU on the free tier to run a useful language model itself.

Run an Ollama model server on hardware you control, then set these Render environment variables:

- `OLLAMA_BASE_URL` = the reachable base URL of your Ollama server (for example `https://your-model-server.example`)
- `OLLAMA_MODEL` = the exact model name installed in Ollama (for example `qwen2.5:0.5b`)

Keep the model server private where possible; use authentication or a secure tunnel before exposing it publicly. Do not put secrets in GitHub.

## Test

- `GET /health`
- `POST /chat` with JSON: `{"message":"Hello Claudina"}`

Until `OLLAMA_BASE_URL` is configured, `/chat` intentionally returns a clear 503 message rather than pretending a real AI model is running.

## Important about memory

This starter does not yet implement persistent conversation memory. Render's ordinary filesystem can be ephemeral. We'll add a persistent database (such as a managed PostgreSQL service) in a later step.
