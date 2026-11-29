import re
from . import config
from .llm import REFUSAL

SYSTEM = ("You are an assistant for teachers in Israel (mainstream and special education). "
          "Answer ONLY from the provided SOURCES and put a citation [n] after every claim. "
          f"If the data is insufficient, reply exactly: \"{REFUSAL}\". "
          "Never invent diagnoses, scores or facts. The output is a draft for teacher review.")


def chunk(text, size=600, overlap=100):
    out, cur = [], ""
    for p in re.split(r"\n\s*\n", text.strip()):
        if cur and len(cur) + len(p) > size:
            out.append(cur.strip())
            cur = cur[-overlap:]
        cur += p + "\n"
    if cur.strip():
        out.append(cur.strip())
    return out


class RAG:
    def __init__(self, llm, store):
        self.llm, self.store = llm, store

    def ingest(self, source, text, scope="global"):
        chunks = chunk(text)
        if chunks:
            self.store.add(self.llm.embed(chunks),
                           [{"source": source, "scope": scope, "text": c} for c in chunks])
        return len(chunks)

    def retrieve(self, query, k=4, scopes=None):
        qv = self.llm.embed([query])[0]
        where = (lambda m: m["scope"] in scopes) if scopes else None
        return [h for h in self.store.search(qv, k, where) if h[0] >= config.MIN_SCORE]

    def answer(self, question, scopes=None, retrieval_query=None, k=4):
        hits = self.retrieve(retrieval_query or question, k, scopes)
        if not hits:
            return {"answer": REFUSAL, "sources": [], "grounded": True}
        ctx = "\n".join(f"[{i}] {m['text']}" for i, (_, m) in enumerate(hits, 1))
        ans = self.llm.generate(SYSTEM, f"SOURCES:\n{ctx}\n\nTASK:\n{question}")
        cited = {int(x) for x in re.findall(r"\[(\d+)\]", ans)}
        # Guardrail: every claim must cite a source that actually exists
        grounded = ans.strip() == REFUSAL or (bool(cited) and cited <= set(range(1, len(hits) + 1)))
        return {"answer": ans, "grounded": grounded,
                "sources": [{"id": i, "source": m["source"], "score": round(s, 3)}
                            for i, (s, m) in enumerate(hits, 1)]}
