import os
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from app.config import QDRANT_URL, EMBEDDING_MODEL, K8S_DIAGNOSTICS_COLLECTION
from app.db.knowledge import SYMPTOM_KEYWORDS

load_dotenv()

loader = DirectoryLoader("data/k8s", glob="**/*.md", loader_cls=TextLoader)
docs = loader.load()

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(docs)

embeddings = FastEmbedEmbeddings(model_name=EMBEDDING_MODEL)
client = QdrantClient(url=QDRANT_URL)

# Add metadata to each chunk based on filename
for chunk in chunks:
    source = chunk.metadata.get("source", "")
    if "pod" in source.lower():
        chunk.metadata["category"] = "pod-lifecycle"
        chunk.metadata["resource_kind"] = "Pod"
    elif "schedul" in source.lower():
        chunk.metadata["category"] = "scheduling"
        chunk.metadata["resource_kind"] = "Pod"
    elif "network" in source.lower():
        chunk.metadata["category"] = "networking"
        chunk.metadata["resource_kind"] = "Service"
    elif "rbac" in source.lower():
        chunk.metadata["category"] = "rbac"
        chunk.metadata["resource_kind"] = "RBAC"
    elif "storage" in source.lower():
        chunk.metadata["category"] = "storage"
        chunk.metadata["resource_kind"] = "PersistentVolume"
    elif "config" in source.lower():
        chunk.metadata["category"] = "config-and-secrets"
        chunk.metadata["resource_kind"] = "ConfigMap"
    elif "cluster" in source.lower():
        chunk.metadata["category"] = "cluster-issues"
        chunk.metadata["resource_kind"] = "Node"
    else:
        chunk.metadata["category"] = "general"
        chunk.metadata["resource_kind"] = "unknown"

    chunk.metadata["chunk_type"] = "description"
    chunk.metadata["severity"] = "medium"
    chunk.metadata["k8s_version"] = "1.28+"

    # Extract symptom keywords from chunk content
    chunk_text_lower = chunk.page_content.lower()
    matched_symptoms = []
    for symptom, keywords in SYMPTOM_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in chunk_text_lower:
                matched_symptoms.append(symptom)
                break
    chunk.metadata["symptoms"] = matched_symptoms

Qdrant.from_documents(
    chunks,
    embeddings,
    url=QDRANT_URL,
    collection_name=K8S_DIAGNOSTICS_COLLECTION,
)
print(f"Ingested {len(chunks)} chunks into '{K8S_DIAGNOSTICS_COLLECTION}' collection")
