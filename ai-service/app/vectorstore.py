"""Векторное хранилище с косинусным поиском. Интерфейс add/search/save
легко заменить на Vertex AI Vector Search или pgvector."""
import json, os
import numpy as np


class VectorStore:
    def __init__(self, path=None):
        self.path, self.vecs, self.meta = path, None, []
        if path and os.path.exists(path + ".json"):
            self.vecs = np.load(path + ".npy")
            self.meta = json.load(open(path + ".json", encoding="utf8"))

    def add(self, vecs, metas):
        self.vecs = vecs if self.vecs is None else np.vstack([self.vecs, vecs])
        self.meta += metas
        self.save()

    def search(self, qv, k=4, where=None):
        if self.vecs is None:
            return []
        scores = self.vecs @ qv
        order = np.argsort(-scores)
        hits = [(float(scores[i]), self.meta[i]) for i in order
                if where is None or where(self.meta[i])]
        return hits[:k]

    def save(self):
        if self.path:
            np.save(self.path + ".npy", self.vecs)
            json.dump(self.meta, open(self.path + ".json", "w", encoding="utf8"), ensure_ascii=False)
