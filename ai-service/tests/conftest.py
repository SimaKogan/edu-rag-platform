import os, tempfile
os.environ["DATA_DIR"] = tempfile.mkdtemp()
if not os.getenv("LIVE"):  # LIVE=1 + GCP_PROJECT => прогон на реальном Gemini
    os.environ.pop("GCP_PROJECT", None)
