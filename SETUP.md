# Quick Start

## Backend (run immediately)

```bash
cd apps/api

# 1. Install deps (first time only)
pip install -e ".[dev]"
python -m spacy download en_core_web_sm

# 2. Run tests
make test

# 3. Run with coverage
make test-cov

# 4. Start dev server (no Redis needed — cache disabled gracefully)
make dev
# → http://localhost:8000/docs
```

## With Redis (Docker)

```bash
# From repo root
docker run -d -p 6379:6379 redis:7.4-alpine

# Then start API — it will connect to Redis automatically
cd apps/api && make dev
```

## Full stack (Docker Compose)

```bash
# From repo root
cp .env.example .env
docker compose -f infra/docker-compose.yml up --build
# API: http://localhost:8000/docs
```

## Frontend

```bash
cd apps/web
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
# → http://localhost:3000
```

## Env vars

Copy `.env.example` to `.env` in `apps/api/` for local dev:

```bash
cp .env.example apps/api/.env
```

Optional: add `GEMINI_API_KEY=your_key` to enable real summarization.
