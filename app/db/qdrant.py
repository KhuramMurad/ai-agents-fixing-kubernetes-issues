from app.config import QDRANT_URL, EMBEDDING_MODEL
from langchain_community.vectorstores import Qdrant as QdrantStore
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from qdrant_client import QdrantClient


_embeddings = None
_vectorstore = None


def get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = FastEmbedEmbeddings(model_name=EMBEDDING_MODEL)
    return _embeddings


def get_qdrant_client():
    return QdrantClient(url=QDRANT_URL)


def get_vectorstore(collection_name: str = "k8s_diagnostics"):
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = QdrantStore(
            client=get_qdrant_client(),
            collection_name=collection_name,
            embeddings=get_embeddings(),
        )
    return _vectorstore
