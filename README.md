# EduRAG: AI assistant for teachers (mainstream & special education)

[![CI](https://github.com/SimaKogan/edu-rag-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/SimaKogan/edu-rag-platform/actions/workflows/ci.yml)

![EduRAG main page](docs/screenshots/ui.png)

![Quality dashboard](docs/screenshots/dashboard.png)

Production-style GenAI backend: **RAG on Vertex AI (Gemini + embeddings)**, FastAPI, groundedness
guardrails, eval-style tests for non-deterministic behavior, and a Kafka-based audit pipeline
with a Spring Boot consumer.

```
Client ─► FastAPI ─► RAG (chunk → embed → vector search) ─► Gemini (Vertex AI)
             │                    │                              │
             │            scope filter (global / student)        guardrail: citations [n] must point to real sources
             └─► Kafka "document.generated" ─► Spring Boot audit-service ─► DB ─► /api/audit/stats
                                                   └─ retries ─► document.generated.DLT
```

## Key design decisions
- **Privacy:** only a pseudonym (`stu_xxxxxxxxxx`) reaches the LLM, Kafka and the audit DB. No names or national IDs (covered by a test).
- **Groundedness:** an answer without valid source citations is flagged `grounded=false`; with no relevant data the model refuses.
- **Offline mode:** without `GCP_PROJECT` a deterministic FakeLLM is used, so CI needs no cloud access.
- **Pluggable vector store:** `VectorStore` (add/search) can be replaced by Vertex AI Vector Search or pgvector.
- **Idempotent consumer:** unique `event_id` makes at-least-once delivery safe.
- **Failure handling:** 3 retries, then `document.generated.DLT`; malformed events skip retries.
- **Production quality signal:** `GET /api/audit/stats` exposes the share of grounded answers.

## Run everything
```bash
cp .env.example .env
docker compose up --build        # waits for Kafka healthcheck; topics persist in a volume. Kafka + ai-service (8000) + audit-service (8081)
```
```bash
curl -X POST localhost:8000/students -H 'content-type: application/json' \
  -d '{"id":"123456782","firstName":"Dana","lastName":"Levi","difficulties":"reading aloud"}'
curl -X POST localhost:8000/ingest -H 'content-type: application/json' \
  -d '{"source":"guide.md","text":"Reading accommodations: reading aloud, extra time."}'
curl -X POST localhost:8000/generate -H 'content-type: application/json' \
  -d '{"student_id":"123456782","kind":"iep","language":"English"}'
curl localhost:8081/api/audit/stats
curl localhost:8081/api/audit
```
Interactive API docs: http://localhost:8000/docs

## Web UI (Next.js 14, TypeScript)
Open http://localhost:3000 after `docker compose up --build`:
1. **Student** form with search and save.
2. **Knowledge base**: paste text or upload PDF / DOCX / TXT / MD (`POST /ingest/file`, 10 MB limit).
3. **Generate** an IEP, curriculum or progress report (English, Hebrew or Russian) with grounded/not-grounded badge and sources.
4. **Quality dashboard**: live `groundedRate` and recent audit events from the Spring Boot service.

The browser only talks to Next.js; `next.config.mjs` rewrites proxy `/api/ai/*` and `/api/audit*` to the backends, so no CORS configuration is needed.
Local dev: `cd web && npm install && npm run dev` (backends on 8000 / 8081, override with `AI_URL` / `AUDIT_URL`).

## Languages
The UI is available in **English, Hebrew (RTL) and Russian** (switcher in the top corner, choice is remembered). Generated documents follow the UI language by default and can be switched independently.

## Tests
```bash
cd ai-service && pip install -r requirements.txt && pytest   # offline, 6 tests
cd audit-service && mvn test                                  # 3 unit tests
```

## Vertex AI (real Gemini)
```bash
gcloud auth application-default login
GCP_PROJECT=your-project uvicorn app.main:app --reload       # from ai-service/
LIVE=1 GCP_PROJECT=your-project pytest                        # run the evals against real Gemini
```
Model names are configurable via `GEN_MODEL` and `EMBED_MODEL`. Pass `"language": "Hebrew"` to `/generate` for Hebrew output.

## Verified behavior
Checked manually with `docker compose up --build`:

| Scenario | Result |
|---|---|
| `POST /generate` → Kafka event → `audit-service` | Row saved; `/api/audit/stats` → `{"total":1,"ungrounded":0,"groundedRate":1.0}` |
| Same `event_id` published again | Duplicate skipped, `total` stays 1 |
| Malformed event (no `event_id` / `student_ref`) | Sent to `document.generated.DLT` without retries |
| Privacy | Events and audit rows contain only the pseudonym |

## Roadmap
Vertex AI Vector Search · PDF/DOCX ingestion · agent with tools
