# AapdaSetu Voice implementation plan

1. **Foundation** - create a typed Next.js frontend, FastAPI backend, environment template, and local demo-mode configuration.
2. **Domain** - implement incidents, priorities, duplicate detection, status history, volunteers, audit history, PIN hashing, and coordinator APIs.
3. **Voice intelligence** - implement Gemini tool orchestration, strict Pydantic inputs, call-session persistence, and a simulator.
4. **Twilio** - implement voice tokens, TwiML, Conversation Relay WebSocket handling, signature validation, and browser calling.
5. **Coordinator UI** - implement landing/calling pages, dashboard, incident detail, map, volunteers, and SSE live updates.
6. **Quality** - add unit tests, API smoke tests, documentation, demo script, and deployment instructions.

Implementation will use SQLite automatically for local/demo operation and PostgreSQL when `DATABASE_URL` is supplied. The local demo is explicitly labeled and never represented as a real Twilio call or emergency dispatch.
