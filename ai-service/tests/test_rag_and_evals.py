"""Testing non-deterministic AI: assert PROPERTIES of the answer and pass rates over
repeated runs, not exact text matches."""
from fastapi.testclient import TestClient
from app.llm import FakeLLM, REFUSAL
from app.main import app, rag
from app.rag import RAG, chunk
from app.vectorstore import VectorStore

client = TestClient(app)
READING = "Reading accommodations: larger font, reading aloud, extra time."
MATH = "Math: visual aids, fractions, concrete manipulatives."


def test_chunking_respects_size():
    assert all(len(c) < 900 for c in chunk(("word " * 50 + "\n\n") * 20))


def test_retrieval_picks_relevant_source():
    r = RAG(FakeLLM(), VectorStore())
    r.ingest("reading.md", READING); r.ingest("math.md", MATH)
    assert r.retrieve("accommodations for reading", k=1)[0][1]["source"] == "reading.md"


def test_refuses_without_context():
    out = RAG(FakeLLM(), VectorStore()).answer("any question")
    assert out["answer"] == REFUSAL and out["sources"] == []


def test_groundedness_pass_rate():
    r = RAG(FakeLLM(), VectorStore()); r.ingest("reading.md", READING)
    runs = [r.answer("accommodations for reading") for _ in range(20)]
    assert sum(o["grounded"] for o in runs) / len(runs) >= 0.95


class Spy(FakeLLM):
    prompts = []
    def generate(self, system, prompt):
        self.prompts.append(prompt); return super().generate(system, prompt)


def test_pipeline_and_no_pii_leak():
    spy = Spy(); rag.llm = spy
    client.post("/ingest", json={"source": "guide.md", "text": READING})
    client.post("/students", json={"id": "123456782", "firstName": "Dana", "lastName": "Levi",
                                   "difficulties": "reading aloud", "goals": "accommodations"})
    res = client.post("/generate", json={"student_id": "123456782", "kind": "iep"}).json()
    assert res["grounded"] and res["sources"]
    assert all("123456782" not in p and "Levi" not in p and "Dana" not in p for p in spy.prompts)


def test_file_upload_docx_and_rejects_unknown_type():
    import io
    from docx import Document
    doc = Document(); doc.add_paragraph("Math accommodations: calculator allowed, extra time on tests.")
    buf = io.BytesIO(); doc.save(buf)
    ok = client.post("/ingest/file", files={"file": ("math.docx", buf.getvalue())})
    assert ok.status_code == 200 and ok.json()["chunks"] >= 1
    assert client.post("/ingest/file", files={"file": ("virus.exe", b"x")}).status_code == 415
