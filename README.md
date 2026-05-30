# RAG Agent

A production-grade Retrieval-Augmented Generation (RAG) AI agent that answers questions using your own documents. Built with FastAPI, LangGraph, Qdrant, and Groq's free LLM API.

## How It Works

```
User question → Retrieve relevant docs from vector DB → LLM generates answer from context only
```

The system follows a two-step LangGraph workflow:

1. **Retrieve** — embeds your question and searches Qdrant (vector database) for the 3 most relevant document chunks
2. **Generate** — feeds those chunks as context to Groq's `llama-3.3-70b-versatile` model, which answers using only that context (no external knowledge leaks in)

This means the LLM can only answer based on what you've ingested — if it's not in your documents, it won't make something up.

## Stack

| Component | Technology |
|-----------|-----------|
| **API server** | FastAPI (Python) |
| **Agent orchestration** | LangGraph |
| **Vector database** | Qdrant |
| **Embeddings** | BAAI/bge-small-en-v1.5 via fastembed (ONNX, no GPU needed) |
| **LLM** | Groq — llama-3.3-70b-versatile (free tier) |
| **Ingestion** | LangChain document loaders + text splitter |
| **UI** | Built-in HTML page + Swagger docs |

## Project Structure

```
├── app/
│   ├── main.py          # FastAPI server, LangGraph agent, HTML page
│   └── ingest.py        # Loads .txt files into Qdrant
├── data/
│   └── sample.txt       # Example documents (add your own .txt files here)
├── .env.example         # Environment variable template
├── docker-compose.yml   # Qdrant + API containers
├── Dockerfile           # API container image
└── requirements.txt     # Python dependencies
```

## Quick Start

### Prerequisites

- Python 3.11 or 3.12
- Docker (for Qdrant) or a hosted Qdrant instance
- A Groq API key — [free at console.groq.com](https://console.groq.com)

### 1. Clone and set up

```bash
git clone <your-repo-url>
cd ai-agents-production
cp .env.example .env
```

Edit `.env` and add your Groq API key:

```ini
GROQ_API_KEY=gsk-your-key-here
QDRANT_URL=http://localhost:6333
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
```

### 2. Start Qdrant

```bash
docker compose up -d qdrant
```

### 3. Install dependencies and ingest documents

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app/ingest.py
```

Add your own `.txt` files to the `data/` directory before ingesting.

### 4. Start the API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

### Docker (full stack)

```bash
docker compose up -d --build
docker compose exec api python app/ingest.py
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Landing page with question input |
| `GET` | `/health` | Health check — `{"status": "ok"}` |
| `POST` | `/ask` | Ask a question — returns answer + context flag |

### Example

```bash
curl -X POST http://localhost:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is OOMKilled?"}'
```

Response:

```json
{
  "answer": "OOMKilled means the payment-worker needs to increase its memory limit.",
  "context_used": true
}
```

## Adding Your Own Documents

1. Place `.txt` files in the `data/` directory
2. Run `python app/ingest.py` (or `docker compose exec api python app/ingest.py`)

The ingester loads all `.txt` files, splits them into 500-character chunks with 50-character overlap, and indexes them in Qdrant.

## License

MIT
