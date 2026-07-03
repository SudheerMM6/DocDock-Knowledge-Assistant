# Demo Script

## Setup
1. Start the backend.
2. Run `python scripts/seed_demo.py`.
3. Open the frontend dashboard.

Docker path:
1. Run `docker compose up --build`.
2. Open `http://localhost:5173`.
3. The API auto-loads sample support documents if the index is empty.

## Demo Questions
- "Can I get a refund for a duplicate purchase?"
- "My account is locked and I changed my phone."
- "I bought gems but they did not show up."
- "Delete all my data."
- "Someone threatened me in chat."

## Flow
1. Show document ingestion and document count.
2. Run a normal billing question and inspect citations.
3. Run a low-confidence or policy-conflict question and inspect fallback.
4. Run an urgent account-lock question and inspect ticket creation.
5. Run retriever ablation and compare dense, sparse, hybrid, and hybrid+rerank.
6. Submit feedback and show it in the feedback table.

## CLI Checks
```powershell
cd backend
python -m app.cli eval --dataset mini --limit 10
python -m app.cli compare-retrievers --dataset mini --limit 10
```
