# Property Management Service Architecture

## Overview
This document describes the architecture of the Property Management Service project. It covers the main application layers, data flow, external components, and background workers.

## Architecture Diagram

```mermaid
flowchart TB
  subgraph Client
    Browser[Browser UI]
  end

  subgraph API[FastAPI Backend]
    Main[app/main.py]
    AuthRouter[/api/auth]
    TenantRouter[/api/tenants]
    TicketRouter[/api/tickets]
    SearchRouter[/api/search]
    VendorRouter[/api/vendors]
    Core[app/core]
    Services[app/services]
    Repos[app/repositories]
    Models[app/models]
    Schemas[app/schemas]
    Storage[app/storage]
    Vector[app/vector]
  end

  subgraph Data[Persistence]
    Postgres[(PostgreSQL)]
    MinIO[(MinIO Object Storage)]
    Qdrant[(Qdrant Vector Store)]
  end

  subgraph Workers[Background Workers]
    TicketAI[Ticket AI Worker]
    Notification[Notification Worker]
    Archive[Archive Worker]
  end

  Browser -->|HTTP/JSON| Main
  Main -->|includes routers| AuthRouter
  Main --> TenantRouter
  Main --> TicketRouter
  Main --> SearchRouter
  Main --> VendorRouter
  TicketRouter --> Services
  TenantRouter --> Services
  SearchRouter --> Services
  AuthRouter --> Services
  Services --> Repos
  Services --> Storage
  Services --> Vector
  Repos --> Postgres
  Storage --> MinIO
  Vector --> Qdrant
  Services -->|async tasks| Workers
  Workers --> Repos
  Workers --> Storage
  Workers --> Vector

  note right of Browser
    UI served from
    app/templates/index.html
    and app/static/index.html
  end

  note right of Services
    Business logic includes:
    - ticket creation
    - tenant management
    - search
    - auth
  end
```

## Key Components

- `app/main.py`
  - FastAPI application entrypoint
  - Registers routers for auth, tenants, tickets, search, and vendors
  - Serves UI templates and static content

- `app/api/`
  - Request routers that define REST endpoints
  - `tenants.py`, `tickets.py`, `search.py`, `auth.py`, `vendors.py`
  - Enforce authentication and route validation

- `app/services/`
  - Implements application logic
  - `ticket_service.py`, `search_service.py`, `auth_service.py`, `vendor_service.py`, `notification_service.py`
  - Coordinates repositories, external storage, vector services, and AI helpers

- `app/repositories/`
  - Data access layer using SQLAlchemy
  - Manages persistence for tenants, tickets, archives, and users

- `app/models/`
  - ORM model definitions for database tables
  - Examples: `Ticket`, `Tenant`, `TicketImage`, `User`, `Vendor`

- `app/schemas/`
  - Pydantic models used for request and response validation

- `app/storage/minio_client.py`
  - Uploads images and attachments to MinIO object storage

- `app/vector/qdrant_client.py`
  - Interacts with Qdrant for semantic search and embeddings

- `app/workers/`
  - Background processing using Celery or a similar queue
  - `ticket_ai_worker.py`, `notification_worker.py`, `archive_worker.py`

## Data Flow

1. User interacts with the UI in the browser.
2. Browser sends authenticated HTTP requests to FastAPI endpoints.
3. FastAPI routers validate requests and forward them to service classes.
4. Services call repositories to read/write database records.
5. Ticket creation stores metadata in PostgreSQL and uploads images to MinIO.
6. AI and semantic search use the embedding service and Qdrant vector store.
7. Background workers process tasks asynchronously and update data stores.

## Search & AI

- Semantic search uses embeddings to find relevant tickets in Qdrant.
- Structured filters support category, status, and exact ticket lookup.
- AI workers classify ticket priority/category and detect duplicates.

## Authentication

- JWT-based authentication protects API endpoints.
- `app/core/security.py` contains auth utilities and role enforcement.

## Notes

- The UI is a single-page dashboard built with HTML and JavaScript.
- The backend uses asynchronous SQLAlchemy sessions to maximize concurrency.
- The project separates concerns into API, services, repositories, and workers for clarity and maintainability.
