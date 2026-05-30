import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
K8S_DIAGNOSTICS_COLLECTION = os.getenv("K8S_DIAGNOSTICS_COLLECTION", "k8s_diagnostics")
