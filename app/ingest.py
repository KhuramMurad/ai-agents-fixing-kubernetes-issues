import os
from dotenv import load_dotenv
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient

load_dotenv()

loader = DirectoryLoader("data", glob="**/*.txt", loader_cls=TextLoader)
docs = loader.load()
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(docs)

embeddings = FastEmbedEmbeddings(model_name=os.getenv("EMBEDDING_MODEL"))
client = QdrantClient(url=os.getenv("QDRANT_URL"))
Qdrant.from_documents(chunks, embeddings, url=os.getenv("QDRANT_URL"), collection_name="docs")
print(f"Ingested {len(chunks)} chunks")
