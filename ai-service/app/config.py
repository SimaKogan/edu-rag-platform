import os
GCP_PROJECT = os.getenv("GCP_PROJECT") or None
GCP_LOCATION = os.getenv("GCP_LOCATION", "us-central1")
GEN_MODEL = os.getenv("GEN_MODEL", "gemini-2.5-flash")
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-005")
KAFKA = os.getenv("KAFKA_BOOTSTRAP") or None
DATA_DIR = os.getenv("DATA_DIR", "data")
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.1"))
