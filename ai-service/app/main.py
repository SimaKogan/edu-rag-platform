import hashlib, json, os
from typing import Literal, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from . import config
from .events import publish
from .llm import get_llm
from .rag import RAG
from .vectorstore import VectorStore

os.makedirs(config.DATA_DIR, exist_ok=True)
DB = os.path.join(config.DATA_DIR, "students.json")
rag = RAG(get_llm(), VectorStore(os.path.join(config.DATA_DIR, "index")))
app = FastAPI(title="EduRAG: AI-помощник учителя", version="0.1.0")

KINDS = {
    "iep": "Составь индивидуальную программу (תוכנית חינוכית אישית): уровень, сильные стороны, измеримые цели, адаптации, оценивание.",
    "curriculum": "Составь программу обучения по предметам с адаптациями под ученика.",
    "report": "Составь отчёт о прогрессе для родителей и команды: достижения, трудности, рекомендации.",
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
    student_id: Optional[str] = None  # None = общая база знаний (методики, шаблоны)


class GenReq(BaseModel):
    student_id: str
    kind: Literal["iep", "curriculum", "report"] = "iep"
    extra: str = ""


def _load():
    return json.load(open(DB, encoding="utf8")) if os.path.exists(DB) else []


def pseudo(student_id):  # в LLM и в события уходит только псевдоним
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


@app.post("/generate")
async def generate(r: GenReq):
    s = next((x for x in _load() if x["id"] == r.student_id), None)
    if not s:
        raise HTTPException(404, "Ученик не найден")
    ref = pseudo(s["id"])
    profile = {k: s[k] for k in ("grade", "track", "diagnosis", "strengths", "difficulties", "goals")}
    task = f"{KINDS[r.kind]}\nПрофиль ученика {ref}: {json.dumps(profile, ensure_ascii=False)}\n{r.extra}"
    res = rag.answer(task, scopes={"global", ref},
                     retrieval_query=f"{r.kind} {profile['track']} {profile['difficulties']} {profile['goals']}")
    await publish("document.generated", {"student_ref": ref, "kind": r.kind, "grounded": res["grounded"]})
    return {**res, "student_ref": ref}
