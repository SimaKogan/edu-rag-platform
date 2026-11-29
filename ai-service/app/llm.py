"""LLM layer: Gemini on Vertex AI in production, deterministic FakeLLM offline and in tests."""
import hashlib, re
import numpy as np
from . import config

REFUSAL = "Insufficient data in the sources."


def _norm(v):
    n = np.linalg.norm(v, axis=1, keepdims=True)
    return v / np.where(n == 0, 1, n)


class FakeLLM:
    dim = 256

    def embed(self, texts):
        out = np.zeros((len(texts), self.dim))
        for i, t in enumerate(texts):
            for w in re.findall(r"\w+", t.lower()):
                out[i, int(hashlib.md5(w.encode()).hexdigest(), 16) % self.dim] += 1
        return _norm(out)

    def generate(self, system, prompt):
        m = re.search(r"\[(\d+)\] (.+)", prompt)
        return f"Draft based on sources: {m.group(2)[:160]} [{m.group(1)}]" if m else REFUSAL


class GeminiLLM:
    def __init__(self):
        from google import genai
        self.client = genai.Client(vertexai=True, project=config.GCP_PROJECT,
                                   location=config.GCP_LOCATION)

    def embed(self, texts):
        r = self.client.models.embed_content(model=config.EMBED_MODEL, contents=texts)
        return _norm(np.array([e.values for e in r.embeddings]))

    def generate(self, system, prompt):
        from google.genai import types
        r = self.client.models.generate_content(
            model=config.GEN_MODEL, contents=prompt,
            config=types.GenerateContentConfig(system_instruction=system, temperature=0.2))
        return r.text or ""


def get_llm():
    return GeminiLLM() if config.GCP_PROJECT else FakeLLM()
