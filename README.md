# Property Service

A scalable AI-powered property service management backend built with FastAPI, PostgreSQL, Redis, Celery, MinIO, Qdrant, and Ollama.

![Architecture](/Arch.png)

## Architecture

- FastAPI backend exposing REST APIs
- PostgreSQL async data persistence with SQLAlchemy
- Redis-backed Celery for background tasks
- MinIO for ticket image storage
- Qdrant for semantic ticket search and duplicate detection
- Ollama for local LLM and embeddings
- Clean architecture with repository and service layers

## Getting Started

### Prerequisites

- Docker & Docker Compose
- Ollama installed locally or via Docker

### Install Ollama models

```bash
ollama pull qwen2.5:7b-instruct
ollama pull nomic-embed-text
```

### Run locally

```bash
docker compose up --build
```

The backend will be available at `http://localhost:8000`.

## API Endpoints

### Tenant

- `POST /api/tenants` - Create a new tenant
- `GET /api/tenants/{tenant_id}` - Retrieve tenant details

### Tickets

- `POST /api/tickets` - Create a ticket
- `GET /api/tickets/{ticket_id}` - Get ticket details
- `PATCH /api/tickets/{ticket_id}/status` - Update ticket status
- `GET /api/tickets?cursor=<last_id>&limit=<n>` - Cursor-based listing

### Search

- `GET /api/search/?q=water leaking` - Hybrid structured and semantic search

## Notes

- JWT authentication is implemented with role-based access control
- Ticket creation triggers AI classification and embedding storage
- Duplicate detection is prepared via Qdrant semantic search
- Notification service is built for placeholder email/SMS notifications



Running the application

```bash 
#Celery worker
celery -A app.workers.ticket_ai_worker worker --loglevel=info --queues=ai
```

```bash
#running app
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

```bash

#running mini0
minio server /tmp/minio --address ":9001"
```

```bash
#redis
redis-server --daemonize no
```

```bash
#logs of qdrant
 podman logs 04b96cb2de02

```

```bash
#running ollama


➜  property-mgmt-service ollama list
NAME                       ID              SIZE      MODIFIED
nomic-embed-text:latest    0a109f422b47    274 MB    25 minutes ago
qwen2.5:7b-instruct        845dbda0ea48    4.7 GB    36 minutes ago

ollama serve
```
