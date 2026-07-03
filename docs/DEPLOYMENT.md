# Deployment Guide

## Verified Path

The verified MVP path is local and keyless:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app.cli seed
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In another terminal:

```powershell
cd frontend
npm ci
npm run dev
```

## Optional Compose Path

```powershell
docker compose up --build
```

Compose defines a PostgreSQL/pgvector database, API migration/start command, and static frontend.
Docker was not installed in the implementation environment, so this configuration was not
executed and must not be described as verified.

## Environment Strategy

- Keep actual `.env` files local and ignored.
- Use `.env.example` as the variable contract.
- Leave external provider/exporter variables blank for keyless mode.
- Keep `ENABLE_RAW_TRACE_TEXT=false`.
- Use environment-specific CORS origins before any hosted deployment.

## Hosted Path

A future hosted deployment can place the static frontend, containerized FastAPI backend, and
PostgreSQL/pgvector on separate managed services. Before doing so:

1. Add production authentication and server-side role enforcement.
2. Add request rate and cost limits.
3. Add durable handoff/tool/audit migrations with downgrade tests.
4. Configure secret management and dependency scanning.
5. Validate CORS, TLS, logging retention, backups, and deletion behavior.
6. Run the fresh-clone and end-to-end audit in the target environment.

No hosted deployment has been performed or claimed.
