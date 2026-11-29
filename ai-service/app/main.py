import hashlib, json, os
from typing import Literal, Optional
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from . import config
from .events import publish
from .extract import extract_text
from .llm import get_llm
from .rag import RAG
from .vectorstore import VectorStore

os.makedirs(config.DATA_DIR, exist_ok=True)
DB = os.path.join(config.DATA_DIR, "students.json")
rag = RAG(get_llm(), VectorStore(os.path.join(config.DATA_DIR, "index")))
app = FastAPI(title="EduRAG: AI assistant for teachers", version="0.1.0")

KINDS = {
    "iep": "Write an individual education plan: current level, strengths, measurable goals, accommodations, assessment.",
    "curriculum": "Write a curriculum by subject with accommodations adapted to the student.",
    "report": "Write a progress report for parents and the team: achievements, difficulties, recommendations.",
}


class Student(BaseModel):
    id: str
    firstName: str
    lastName: str
    grade: str = ""
    track: Literal["regular", "special"] = "regular"
    diagnosis: str = ""
    strengths: str = ""
    difficulties: str = ""
    goals: str = ""


class IngestReq(BaseModel):
    source: str
    text: str
    student_id: Optional[str] = None  # None = shared knowledge base (guidelines, templates)


class GenReq(BaseModel):
    student_id: str
    kind: Literal["iep", "curriculum", "report"] = "iep"
    extra: str = ""
    language: str = "English"  # e.g. "Hebrew"


def _load():
    return json.load(open(DB, encoding="utf8")) if os.path.exists(DB) else []


def pseudo(student_id):  # only the pseudonym goes to the LLM and to events
    return "stu_" + hashlib.sha256(student_id.encode()).hexdigest()[:10]


@app.get("/health")
def health():
    return {"ok": True, "mode": "vertex" if config.GCP_PROJECT else "offline"}


@app.post("/students")
def upsert(s: Student):
    all_ = [x for x in _load() if x["id"] != s.id] + [s.model_dump()]
    json.dump(all_, open(DB, "w", encoding="utf8"), ensure_ascii=False, indent=2)
    return {"ok": True}


@app.get("/students/search")
def search(q: str = ""):
    q = q.lower()
    return [s for s in _load() if not q or q in s["id"] or q in f"{s['firstName']} {s['lastName']}".lower()]


@app.post("/ingest")
def ingest(r: IngestReq):
    scope = pseudo(r.student_id) if r.student_id else "global"
    return {"chunks": rag.ingest(r.source, r.text, scope)}


@app.post("/ingest/file")
async def ingest_file(file: UploadFile = File(...), student_id: Optional[str] = Form(None)):
    data = await file.read()
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, "File too large (max 10 MB)")
    try:
        text = extract_text(file.filename or "", data)
    except ValueError as e:
        raise HTTPException(415, str(e))
    if not text.strip():
        raise HTTPException(422, "No extractable text (scanned PDF?)")
    scope = pseudo(student_id) if student_id else "global"
    return {"chunks": rag.ingest(file.filename, text, scope)}


@app.post("/generate")
async def generate(r: GenReq):
    s = next((x for x in _load() if x["id"] == r.student_id), None)
    if not s:
        raise HTTPException(404, "Student not found")
    ref = pseudo(s["id"])
    profile = {k: s[k] for k in ("grade", "track", "diagnosis", "strengths", "difficulties", "goals")}
    task = f"{KINDS[r.kind]}\nWrite the document in {r.language}.\nStudent profile {ref}: {json.dumps(profile, ensure_ascii=False)}\n{r.extra}"
    res = rag.answer(task, scopes={"global", ref},
                     retrieval_query=f"{r.kind} {profile['track']} {profile['difficulties']} {profile['goals']}")
    await publish("document.generated", {"student_ref": ref, "kind": r.kind, "grounded": res["grounded"]})
    return {**res, "student_ref": ref}
