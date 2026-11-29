"""Тесты недетерминированного AI: проверяем СВОЙСТВА ответа и долю успешных прогонов,
а не точное совпадение текста."""
from fastapi.testclient import TestClient
from app.llm import FakeLLM, REFUSAL
from app.main import app, rag
from app.rag import RAG, chunk
from app.vectorstore import VectorStore

client = TestClient(app)
READING = "Адаптации по чтению: увеличенный шрифт, чтение вслух, дополнительное время."
MATH = "Математика: наглядные материалы, дроби, конкретные манипулятивы."


def test_chunking_respects_size():
    assert all(len(c) < 900 for c in chunk(("слово " * 50 + "\n\n") * 20))


def test_retrieval_picks_relevant_source():
    r = RAG(FakeLLM(), VectorStore())
    r.ingest("reading.md", READING); r.ingest("math.md", MATH)
    assert r.retrieve("адаптации для чтения", k=1)[0][1]["source"] == "reading.md"


def test_refuses_without_context():
    out = RAG(FakeLLM(), VectorStore()).answer("любой вопрос")
    assert out["answer"] == REFUSAL and out["sources"] == []


def test_groundedness_pass_rate():
    r = RAG(FakeLLM(), VectorStore()); r.ingest("reading.md", READING)
    runs = [r.answer("адаптации для чтения") for _ in range(20)]
    assert sum(o["grounded"] for o in runs) / len(runs) >= 0.95


class Spy(FakeLLM):
    prompts = []
    def generate(self, system, prompt):
        self.prompts.append(prompt); return super().generate(system, prompt)


def test_pipeline_and_no_pii_leak():
    spy = Spy(); rag.llm = spy
    client.post("/ingest", json={"source": "guide.md", "text": READING})
    client.post("/students", json={"id": "123456782", "firstName": "Дана", "lastName": "Леви",
                                   "difficulties": "чтение вслух", "goals": "адаптации"})
    res = client.post("/generate", json={"student_id": "123456782", "kind": "iep"}).json()
    assert res["grounded"] and res["sources"]
    assert all("123456782" not in p and "Леви" not in p for p in spy.prompts)
