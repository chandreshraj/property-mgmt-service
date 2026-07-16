from prometheus_client import Counter, Histogram

LLM_REQUESTS_TOTAL = Counter(
    "ai_llm_requests_total",
    "Total number of LLM requests",
    ["model", "mode", "status"],
)
LLM_REQUEST_DURATION_SECONDS = Histogram(
    "ai_llm_request_duration_seconds",
    "LLM request duration in seconds",
    ["model", "mode"],
)
LLM_REQUEST_ERRORS_TOTAL = Counter(
    "ai_llm_request_errors_total",
    "Total number of failed LLM requests",
    ["model", "mode"],
)

EMBEDDING_REQUESTS_TOTAL = Counter(
    "ai_embedding_requests_total",
    "Total number of embedding requests",
    ["model", "mode", "status"],
)
EMBEDDING_REQUEST_DURATION_SECONDS = Histogram(
    "ai_embedding_request_duration_seconds",
    "Embedding request duration in seconds",
    ["model", "mode"],
)
EMBEDDING_REQUEST_ERRORS_TOTAL = Counter(
    "ai_embedding_request_errors_total",
    "Total number of failed embedding requests",
    ["model", "mode"],
)

QDRANT_UPLOAD_REQUESTS_TOTAL = Counter(
    "ai_qdrant_upload_requests_total",
    "Total number of Qdrant vector upload requests",
    ["collection"],
)
QDRANT_UPLOAD_DURATION_SECONDS = Histogram(
    "ai_qdrant_upload_duration_seconds",
    "Qdrant vector upload duration in seconds",
    ["collection"],
)
QDRANT_SEARCH_REQUESTS_TOTAL = Counter(
    "ai_qdrant_search_requests_total",
    "Total number of Qdrant vector search requests",
    ["collection"],
)
QDRANT_SEARCH_DURATION_SECONDS = Histogram(
    "ai_qdrant_search_duration_seconds",
    "Qdrant vector search duration in seconds",
    ["collection"],
)
