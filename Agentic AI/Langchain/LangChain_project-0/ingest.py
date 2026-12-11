"""
Ingestion Pipeline - Run this once (or when adding new documents)
Loads PDFs, splits into chunks, embeds, and stores in ChromaDB.
"""
from langchain_community.document_loaders import PyPDFLoader
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

# --- Configuration ---
PERSIST_DIR = "./.chroma_db"
EMBEDDING_MODEL = "mxbai-embed-large:latest"
OLLAMA_BASE_URL = "http://localhost:11434"

# --- List of PDFs to ingest ---
PDF_PATHS = [
    "D:\\personal-dev-hub\\Agentic AI\\Langchain\\NIPS-2017-attention-is-all-you-need-Paper.pdf",
    # Add more PDFs here as needed:
    # "D:\\path\\to\\another-paper.pdf",
]

# --- Load documents ---
print("Loading documents...")
all_docs = []
for path in PDF_PATHS:
    print(f"  Loading: {os.path.basename(path)}")
    all_docs.extend(PyPDFLoader(path).load())
print(f"Loaded {len(all_docs)} pages from {len(PDF_PATHS)} PDF(s)")

# --- Split into chunks ---
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ".", " "]
)
chunks = splitter.split_documents(all_docs)
print(f"Split into {len(chunks)} chunks")

# --- Set up embedding model ---
embedding = OllamaEmbeddings(
    model=EMBEDDING_MODEL,
    base_url=OLLAMA_BASE_URL,
)

# --- Store in ChromaDB (with duplicate detection) ---
vectorstore = Chroma(
    persist_directory=PERSIST_DIR,
    embedding_function=embedding,
)

existing_ids = set(vectorstore.get()["ids"])
new_chunks = []
new_ids = []
for i, chunk in enumerate(chunks):
    doc_id = f"{chunk.metadata.get('source', 'unknown')}_{chunk.metadata.get('page', 0)}_{i}"
    if doc_id not in existing_ids:
        new_chunks.append(chunk)
        new_ids.append(doc_id)

if new_chunks:
    print(f"Embedding and storing {len(new_chunks)} new chunks...")
    vectorstore.add_documents(documents=new_chunks, ids=new_ids)
    print("Done! Vectorstore updated.")
else:
    print("No new chunks to add — all documents already in DB.")

print(f"Total documents in DB: {vectorstore._collection.count()}")
