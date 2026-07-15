```mermaid
flowchart LR

%% ===========================
%% Client Layer
%% ===========================
subgraph Client
    Browser["🌐 Web Dashboard<br/>HTML / JS / CSS"]
    Mobile["📱 Mobile App"]
end

%% ===========================
%% API Layer
%% ===========================
subgraph API["FastAPI Service"]

    Main["main.py"]

    subgraph Routers
        Auth["Auth Router"]
        Tenant["Tenant Router"]
        Ticket["Ticket Router"]
        Vendor["Vendor Router"]
        Search["Search Router"]
    end

    subgraph Services
        AuthSvc["Auth Service"]
        TenantSvc["Tenant Service"]
        TicketSvc["Ticket Service"]
        VendorSvc["Vendor Service"]
        SearchSvc["Search Service"]
        NotifySvc["Notification Service"]
    end

    subgraph Repository
        TenantRepo["Tenant Repository"]
        TicketRepo["Ticket Repository"]
        VendorRepo["Vendor Repository"]
        UserRepo["User Repository"]
    end
end

%% ===========================
%% Storage Layer
%% ===========================
subgraph Storage

    Postgres[("PostgreSQL")]

    MinIO[("MinIO Object Storage")]

    Qdrant[("Qdrant Vector DB")]

end

%% ===========================
%% AI Layer
%% ===========================
subgraph AI

    Embed["Embedding Service"]

    LLM["LLM / AI Model"]

end

%% ===========================
%% Background Processing
%% ===========================
subgraph Workers

    Queue["Celery / Redis Queue"]

    TicketWorker["Ticket AI Worker"]

    NotifyWorker["Notification Worker"]

    ArchiveWorker["Archive Worker"]

end

%% ===========================
%% User Requests
%% ===========================

Browser --> Main
Mobile --> Main

Main --> Auth
Main --> Tenant
Main --> Ticket
Main --> Vendor
Main --> Search

%% ===========================
%% Router → Services
%% ===========================

Auth --> AuthSvc
Tenant --> TenantSvc
Ticket --> TicketSvc
Vendor --> VendorSvc
Search --> SearchSvc

%% ===========================
%% Service → Repository
%% ===========================

TenantSvc --> TenantRepo
TicketSvc --> TicketRepo
VendorSvc --> VendorRepo
AuthSvc --> UserRepo

%% ===========================
%% Repository → Database
%% ===========================

TenantRepo --> Postgres
TicketRepo --> Postgres
VendorRepo --> Postgres
UserRepo --> Postgres

%% ===========================
%% Image Upload
%% ===========================

TicketSvc --> MinIO

%% ===========================
%% Semantic Search
%% ===========================

SearchSvc --> Embed
Embed --> Qdrant

TicketSvc --> Embed

%% ===========================
%% AI Classification
%% ===========================

Embed --> LLM
LLM --> TicketWorker

%% ===========================
%% Async Processing
%% ===========================

TicketSvc --> Queue
NotifySvc --> Queue

Queue --> TicketWorker
Queue --> NotifyWorker
Queue --> ArchiveWorker

TicketWorker --> TicketRepo
TicketWorker --> Qdrant

NotifyWorker --> UserRepo

ArchiveWorker --> MinIO
ArchiveWorker --> Postgres

```