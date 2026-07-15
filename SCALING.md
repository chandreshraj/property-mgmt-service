# Scaling the Property Management Service

This document explains how to scale the Property Management Service across application, data, storage, search, and background processing layers.

## 1. Scale the FastAPI backend

### Use multiple worker processes
- Run FastAPI with Uvicorn/Gunicorn in production.
- Example: `gunicorn -k uvicorn.workers.UvicornWorker -w 4 app.main:app`
- Increase `-w` based on CPU cores and workload.

### Deploy behind a load balancer or reverse proxy
- Use NGINX, Traefik, or AWS ALB to distribute requests across app instances.
- Make sure health checks are configured and sticky sessions are not required.

### Separate read vs write traffic
- Keep endpoints logically separate so read-heavy routes like ticket listing and search can scale independently.
- Cache list responses where appropriate.

### Use asynchronous I/O
- The backend already uses async SQLAlchemy and async routes. Keep this pattern for I/O-bound workloads.
- Avoid blocking code in request handlers.

## 2. Scale the database

### Use a managed PostgreSQL solution or clustered database
- For production, prefer managed PostgreSQL (AWS RDS, Cloud SQL, Azure Database) or a highly available cluster.

### Add read replicas
- Route read-only queries to replicas where possible.
- Keep writes on the primary database.

### Optimize queries and indexes
- Add indexes on columns used for filtering and sorting, such as `created_at`, `status`, `category`, and `tenant_id`.
- Use database migrations to keep schema optimized.

### Use connection pooling
- Configure SQLAlchemy connection pooling.
- For async SQLAlchemy, use a pool size appropriate for worker concurrency.
- Example: `pool_size=20`, `max_overflow=10`.

### Consider caching
- Use Redis or Memcached for cacheable layers:
  - Frequently read ticket lists
  - Tenant metadata
  - Authentication session or token metadata
- Invalidate caches on relevant updates.

## 3. Scale object storage

### Use MinIO in distributed mode
- MinIO supports cluster mode for high availability and horizontal scaling.
- Store ticket images and attachments in MinIO and keep metadata in PostgreSQL.

### Separate storage and app traffic
- Serve static and uploaded assets through a CDN or object proxy.
- Offload direct file uploads/downloads from the app.

## 4. Scale vector search and embeddings

### Scale Qdrant
- Use Qdrant clustering or distributed deployment for large index sizes and high search volume.
- Monitor query latency and memory usage.

### Batch embedding generation
- If using expensive embedding calls, batch requests when possible.
- Cache embeddings for common queries.

### Offload semantic search work
- Keep semantic search separated from core ticket CRUD operations.
- Use cached search results for repeated queries.

## 5. Scale background workers

### Increase worker capacity
- Run multiple Celery worker instances for `ticket_ai_worker`, `notification_worker`, and `archive_worker`.
- Use separate queues for different workloads.
- Example queues:
  - `ai`
  - `notifications`
  - `archive`

### Use durable message broker
- Use Redis, RabbitMQ, or another broker suitable for your workload.
- Ensure the broker is highly available and persistent across restarts.

### Separate concerns into worker pools
- Scale AI processing workers separately from notification workers.
- This prevents long-running AI tasks from blocking simple notification jobs.

### Monitor task queue length
- Track queues for backlog and latency.
- Add more workers when backlog grows.

## 6. Scale authentication and security

### Separate auth service if needed
- If auth becomes a bottleneck, move JWT issuance and validation into a dedicated service or middleware.

### Use short-lived tokens and refresh tokens
- Keep auth tokens small and short-lived.
- Validate tokens at the gateway level if supported.

## 7. Scale the UI and static delivery

### Use a CDN for static assets
- Serve HTML, CSS, JS, and image assets through a CDN.
- Reduce load on the backend and improve response times.

### Keep the UI lightweight
- Avoid large client-side bundles.
- Use efficient DOM updates and only fetch required ticket data.

## 8. Monitoring and observability

### Add metrics and logging
- Collect request latency, error rates, and throughput.
- Monitor database connections, worker queue length, and Qdrant search latency.

### Use tracing and alerts
- Instrument key request flows.
- Add alerts for high error rates, slow requests, or worker backlogs.

## 9. Deployment strategies

### Use containers
- Package the app in Docker and deploy with Kubernetes, ECS, or another container platform.
- Use separate containers for:
  - FastAPI application
  - Celery workers
  - MinIO (or external object storage)
  - Qdrant
  - Database

### Use blue/green or rolling updates
- Deploy new versions without downtime.
- Keep at least one healthy instance serving traffic during updates.

## 10. Practical next steps

1. Add monitoring and logging first.
2. Scale app instances horizontally behind a load balancer.
3. Move storage to distributed MinIO and scale Qdrant.
4. Add worker pools for AI and notifications.
5. Optimize database indexes and add read replicas.

---

This scaling plan is designed to keep the current architecture intact while letting each layer grow independently as demand increases.