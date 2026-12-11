from langchain_community.document_loaders import PyPDFLoader, WebBaseLoader, WikipediaLoader
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
# use utf 8 encoding for file reading 

pdf_docs = PyPDFLoader("D:\\personal-dev-hub\\Agentic AI\\Langchain\\NIPS-2017-attention-is-all-you-need-Paper.pdf").load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ".", " "]
)
chunks = splitter.split_documents(pdf_docs)
print(f"Number of chunks: {len(chunks)}")
# for i, chunk in enumerate(chunks[:5]):
#     print(f"\n--- Chunk {i} ---")
#     print(chunk.page_content)

embedding = OllamaEmbeddings(
    model="mxbai-embed-large:latest",
    base_url="http://localhost:11434"
)

persist_dir = "./.chroma_db"

# Always open (or create) the vectorstore
vectorstore = Chroma(
    persist_directory=persist_dir,
    embedding_function=embedding,
)

# Generate unique IDs for each chunk to avoid duplicates
existing_ids = set(vectorstore.get()["ids"])
new_chunks = []
new_ids = []
for i, chunk in enumerate(chunks):
    doc_id = f"{chunk.metadata.get('source', 'unknown')}_{chunk.metadata.get('page', 0)}_{i}"
    if doc_id not in existing_ids:
        new_chunks.append(chunk)
        new_ids.append(doc_id)

if new_chunks:
    print(f"Adding {len(new_chunks)} new chunks to Chroma DB...")
    vectorstore.add_documents(documents=new_chunks, ids=new_ids)
else:
    print("No new chunks to add, all documents already in DB.")

print("Done")

query = "What is the Transformer architecture?"

results = vectorstore.similarity_search(query, k=3)

for i, doc in enumerate(results):
    print(f"\n--- Result {i + 1} ---")
    print(doc.page_content)
    print("Metadata:", doc.metadata)