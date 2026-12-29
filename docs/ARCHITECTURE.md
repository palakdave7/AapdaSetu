# Architecture

```mermaid
flowchart LR
    Caller -->|Browser call| Twilio
    Twilio -->|Conversation Relay| WebSocket
    WebSocket --> FastAPI
    FastAPI --> Gemini
    FastAPI --> PriorityEngine
    FastAPI --> PostgreSQL
    PostgreSQL --> Dashboard
    Dashboard -->|SSE| Coordinator
```

The backend owns validation, deterministic priority, persistent incident state, and external integrations. Gemini is never allowed to independently decide incident priority or execute arbitrary operations.
