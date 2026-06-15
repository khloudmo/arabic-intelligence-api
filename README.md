# Arabic Intelligence API (AIA)

Production-grade Arabic NLP backend system with FastAPI, HuggingFace Transformers, and clean architecture.

## Features

- **Text Classification (Sentiment Analysis)**: Arabic sentiment analysis using CAMeLBERT
- **Dialect Detection**: Detect MSA or Egyptian dialect
- **Question Answering (RAG-style)**: Extractive QA with chunking, embeddings, similarity scoring, and retrieved chunks with metadata
- **JWT Authentication**: Secure access to all NLP endpoints
- **Rate Limiting**: 10 requests per minute per IP (Redis-backed with in-memory fallback)
- **Redis Caching**: Cache classification and dialect results with fallback if Redis is down
- **Structured Logging**: JSON logs with request tracking
- **Configuration Management**: Environment-based config
- **Error Handling**: Global exception handlers
- **Docker Support**: Containerized deployment with Redis service
- **API Documentation**: Auto-generated Swagger UI

## Architecture

```
/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/    # REST endpoints
│   ├── config/               # Configuration
│   ├── core/                 # Core utilities (logging)
│   ├── ml/                   # ML models and pipelines
│   ├── schemas/              # Pydantic models
│   └── utils/
├── tests/
├── main.py                   # FastAPI app entrypoint
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Getting Started

### Prerequisites

- Python 3.11+
- Docker (optional)

### Local Installation

1. Clone the repo
2. Create virtual environment: `python -m venv venv`
3. Activate venv:
   - Windows: `.\venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env`
6. (Optional) Start Redis locally or with Docker:
   ```bash
   docker run -p 6379:6379 redis:7-alpine
   ```
7. Run the server: `uvicorn main:app --reload`

### API Documentation

Visit http://localhost:8000/docs for Swagger UI.

## API Endpoints

### POST /api/v1/auth/login
Login to get JWT token
```json
{
  "username": "testuser",
  "password": "testpassword"
}
```

### POST /api/v1/classify
Classify Arabic text sentiment (Requires Bearer token)
```json
{
  "text": "أحب هذا المنتج"
}
```

### POST /api/v1/dialect
Detect dialect (MSA or Egyptian) (Requires Bearer token)
```json
{
  "text": "ازيك يا باشا؟"
}
```

### POST /api/v1/qa
Answer question from context (Requires Bearer token)
```json
{
  "question": "ما عاصمة مصر؟",
  "context": "عاصمة مصر هي القاهرة"
}
```

## Docker Deployment

### Production (Multi-stage Build)

To start the API and Redis with one command:

```bash
docker-compose up -d --build
```

This will:
- Build a small production-optimized Docker image (multi-stage build)
- Start Redis (with health check and persistence)
- Start the API (with 2 workers and health check)
- Automatically restart containers if they fail

The API will be available at http://localhost:8000

## Evaluation

To run model evaluation:

```bash
python evaluate.py
```

This will:
- Evaluate classification accuracy and confidence
- Evaluate dialect detection accuracy and confidence
- Measure QA latency
- Save results to `evaluation_results.json`
- Log all metrics
