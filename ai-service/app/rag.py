import re
from . import config
from .llm import REFUSAL

SYSTEM = ("Ты помощник учителя в Израиле (хинух ригиль и хинух мюхад). Отвечай ТОЛЬКО по "
          "переданным ИСТОЧНИКАМ и после каждого утверждения ставь ссылку [n]. Если данных "
          f"недостаточно — ответь ровно: «{REFUSAL}». Не выдумывай диагнозы, баллы и факты. "
          "Документ — черновик для проверки учителем.")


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
        ans = self.llm.generate(SYSTEM, f"ИСТОЧНИКИ:\n{ctx}\n\nЗАДАЧА:\n{question}")
        cited = {int(x) for x in re.findall(r"\[(\d+)\]", ans)}
        # Guardrail: каждое утверждение должно ссылаться на реально существующий источник
        grounded = ans.strip() == REFUSAL or (bool(cited) and cited <= set(range(1, len(hits) + 1)))
        return {"answer": ans, "grounded": grounded,
                "sources": [{"id": i, "source": m["source"], "score": round(s, 3)}
                            for i, (s, m) in enumerate(hits, 1)]}
