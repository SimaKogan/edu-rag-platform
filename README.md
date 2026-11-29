# EduRAG: AI-помощник учителя (хинух ригиль / хинух мюхад)

Production-подход к GenAI: **RAG на Vertex AI (Gemini + embeddings)**, FastAPI, guardrails,
eval-тесты для недетерминированного поведения, события в Kafka.

    Клиент ─► FastAPI ─► RAG (chunk → embed → vector search) ─► Gemini (Vertex AI)
                 │                      │                          │
              Kafka events        scope-фильтр (global / ученик)   guardrail: ссылки [n] только на реальные источники

## Ключевые решения
- **Приватность:** в LLM и в события уходит только псевдоним `stu_xxx`, без ת״ז и ФИО (проверяется тестом).
- **Groundedness:** ответ без валидных ссылок на источники помечается `grounded=false`; без данных — отказ.
- **Офлайн-режим:** без `GCP_PROJECT` работает детерминированный FakeLLM, CI не требует облака.
- **Сменное хранилище:** `VectorStore` (add/search) заменяется на Vertex AI Vector Search или pgvector.

## Запуск
    cd ai-service
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    pytest                                   # офлайн-тесты и evals
    uvicorn app.main:app --reload            # http://localhost:8000/docs

Vertex AI: `gcloud auth application-default login`, затем `GCP_PROJECT=ваш-проект uvicorn app.main:app`.
Прогон evals на реальном Gemini: `LIVE=1 GCP_PROJECT=ваш-проект pytest`.

## Пример
    curl -X POST localhost:8000/ingest -H 'content-type: application/json' \
      -d '{"source":"guide.md","text":"Адаптации по чтению: увеличенный шрифт, чтение вслух."}'
    curl -X POST localhost:8000/students -H 'content-type: application/json' \
      -d '{"id":"123456782","firstName":"Дана","lastName":"Леви","difficulties":"чтение вслух"}'
    curl -X POST localhost:8000/generate -H 'content-type: application/json' \
      -d '{"student_id":"123456782","kind":"iep"}'

## Audit-service (Spring Boot 3 + Kafka)
`ai-service` публикует `document.generated` (ключ = `student_ref`) → `audit-service` потребляет и пишет аудит в БД.
- **Идемпотентность:** уникальный `event_id`, дубликаты при at-least-once доставке пропускаются.
- **Отказоустойчивость:** 3 повтора, затем `document.generated.DLT`; невалидные события сразу в DLT.
- **Мониторинг качества AI:** `GET /api/audit/stats` возвращает долю grounded-ответов.

    docker compose up --build
    curl -X POST localhost:8000/students -H 'content-type: application/json' \
      -d '{"id":"123456782","firstName":"Дана","lastName":"Леви","difficulties":"чтение вслух"}'
    curl -X POST localhost:8000/ingest -H 'content-type: application/json' \
      -d '{"source":"guide.md","text":"Адаптации по чтению: чтение вслух, доп. время."}'
    curl -X POST localhost:8000/generate -H 'content-type: application/json' \
      -d '{"student_id":"123456782","kind":"iep"}'
    curl localhost:8080/api/audit/stats
    curl localhost:8080/api/audit

Тесты Java: `cd audit-service && mvn test`.

## Roadmap
Next.js UI · Vertex AI Vector Search · загрузка PDF/DOCX · агент с tools
