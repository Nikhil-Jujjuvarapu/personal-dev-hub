"""
Query Pipeline - Run this whenever users ask questions.
Connects to the existing ChromaDB and performs similarity search.
No loading, splitting, or embedding of documents happens here.
"""
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
import sys
sys.stdout.reconfigure(encoding='utf-8')

# --- Configuration (must match ingest.py) ---
PERSIST_DIR = "./.chroma_db"
EMBEDDING_MODEL = "mxbai-embed-large:latest"
OLLAMA_BASE_URL = "http://localhost:11434"

# --- Connect to existing vectorstore ---
embedding = OllamaEmbeddings(
    model=EMBEDDING_MODEL,
    base_url=OLLAMA_BASE_URL,
)

vectorstore = Chroma(
    persist_directory=PERSIST_DIR,
    embedding_function=embedding,
)

print(f"Connected to ChromaDB ({vectorstore._collection.count()} documents)")

# --- Query ---
query = input("\nAsk a question: ")

context = vectorstore.similarity_search(query, k=3)

llm = ChatOllama(
    model="gemma3:latest",
    base_url="http://localhost:11434",
    temperature=0
)


grammer_correct_prompt = f"""
You are a grammer correction assistant.

Correct the user's question and return the corrected question.

User Question:
{query}

Corrected Question:
"""

grammer_correct_response = llm.invoke(grammer_correct_prompt)
corrected_question = grammer_correct_response.content
print("Corrected Question:", corrected_question)

prompt = f"""
You are a RAG-based question answering assistant.

Answer the user's question using ONLY the information provided
in the context below.

If the answer cannot be found in the context, say:
"I don't know based on the provided context."

Do not make up information. Make sure the sentence formation is correct and make sure that sentence is grammatically correct and is a complete sentence.

Context:
{context}

User Question:
{corrected_question}



Answer:
"""


response = llm.invoke(prompt)
print(response.content)
# for i, doc in enumerate(results):
#     print(f"\n--- Result {i + 1} ---")
#     print(doc.page_content)
#     print(f"\n📄 Source: {doc.metadata.get('source', 'N/A')} | Page: {doc.metadata.get('page_label', 'N/A')}")
