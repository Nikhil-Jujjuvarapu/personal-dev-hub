# ChromaDB — A Beginner's Guide

> Using your "Attention Is All You Need" PDF as a running example

---

## What is ChromaDB?

ChromaDB is an **open-source vector database** — it stores text as high-dimensional numerical vectors (embeddings) so you can search by **meaning** rather than exact keywords.

Think of it like this:

| Traditional DB | ChromaDB |
|---|---|
| `WHERE title = 'Transformer'` | "Find me chunks that *talk about* the Transformer architecture" |
| Exact match | Semantic similarity |

---

## The Schema — What's Inside Your DB

ChromaDB has a simple hierarchy:

```
ChromaDB (PersistentClient)
  └── Collection: "langchain"          ← like a "table"
        └── 43 Records                 ← one per chunk from your PDF
              ├── id          (string)
              ├── document    (string)
              ├── embedding   (float[1024])
              └── metadata    (dict)
```

### Your Actual Data

Every record in your collection has **4 fields**:

### 1. `id` — Unique Identifier (string)

Each chunk gets a unique ID. In your case, we built them from the source path + page + chunk index:

```
D:\personal-dev-hub\...\NIPS-2017-...-Paper.pdf_0_0
D:\personal-dev-hub\...\NIPS-2017-...-Paper.pdf_0_1
D:\personal-dev-hub\...\NIPS-2017-...-Paper.pdf_1_2
...
```

> [!TIP]
> IDs are how ChromaDB prevents duplicates. If you try to `add` a document with an existing ID, it gets **upserted** (updated). This is why we generate deterministic IDs in your script.

---

### 2. `document` — The Raw Text (string)

The actual chunk text. For example, your first chunk contains:

```
Attention Is All You Need
Ashish Vaswani*
Google Brain
avaswani@google.com
...
```

This is stored as-is so you can retrieve the original text after a search.

---

### 3. `embedding` — The Vector Representation (float[1024])

This is the **heart of ChromaDB**. Each chunk's text is converted into a **1024-dimensional vector** by your embedding model (`mxbai-embed-large`).

```
[0.0234, -0.1567, 0.0891, 0.2345, ..., -0.0123]   <- 1,024 numbers
```

**How similarity search works:**

```mermaid
flowchart LR
    A["Your Query: What is the Transformer?"] --> B["Embed Query to float 1024"]
    B --> C["Compare against all 43 chunk vectors"]
    C --> D["Return top-k closest matches"]
```

"Closeness" is measured by **cosine similarity** (default) — vectors pointing in similar directions are considered similar in meaning.

---

### 4. `metadata` — Structured Key-Value Pairs (dict)

Extra info attached to each chunk. Your PDF chunks have **24 metadata fields**:

| Key | Example Value | Description |
|---|---|---|
| `source` | `D:\...\NIPS-2017-...-Paper.pdf` | File path |
| `page` | `2` | Page number (0-indexed) |
| `page_label` | `"3"` | Display page label |
| `title` | `"Attention is All you Need"` | Paper title |
| `author` | `"Ashish Vaswani, Noam Shazeer, ..."` | Authors |
| `total_pages` | `11` | Total pages in PDF |
| `publisher` | `"Curran Associates, Inc."` | Publisher |
| `date` | `"2017"` | Publication date |

> [!NOTE]
> Metadata is **filterable**. You can narrow searches like: "Find chunks about Transformers, but only from page 3 onwards."

---

## How Your Script Maps to ChromaDB Operations

### Creating / Opening a DB

```python
# Opens existing DB or creates a new one at this path
vectorstore = Chroma(
    persist_directory="./.chroma_db",   # stored on disk as SQLite + parquet
    embedding_function=embedding,        # used to embed queries at search time
)
```

### Adding Documents

```python
# Embeds each chunk and stores: id + document + embedding + metadata
vectorstore.add_documents(documents=new_chunks, ids=new_ids)
```

What happens under the hood:

```mermaid
flowchart TD
    A["Chunk text: Attention Is All You Need..."] --> B["Ollama mxbai-embed-large"]
    B --> C["Produces float 1024 vector"]
    C --> D["Store in ChromaDB"]
    D --> E["id: ...pdf_0_0"]
    D --> F["document: Attention Is All..."]
    D --> G["embedding: 0.02, -0.15, ..."]
    D --> H["metadata: page 0, title ..."]
```

### Querying (Similarity Search)

```python
results = vectorstore.similarity_search(query, k=3)
```

Steps:
1. Embeds your query string using the same model
2. Compares query vector against all 43 stored vectors
3. Returns the 3 closest matches as `Document` objects

---

## Common Operations Cheat Sheet

| Operation | Code |
|---|---|
| **Search by meaning** | `vectorstore.similarity_search("query", k=3)` |
| **Search with scores** | `vectorstore.similarity_search_with_score("query", k=3)` |
| **Filter by metadata** | `vectorstore.similarity_search("query", k=3, filter={"page": 2})` |
| **Get all docs** | `vectorstore.get()` |
| **Get doc count** | `vectorstore._collection.count()` |
| **Delete by ID** | `vectorstore.delete(ids=["id1", "id2"])` |
| **Delete collection** | `vectorstore.delete_collection()` |
| **Use as retriever** | `retriever = vectorstore.as_retriever(search_kwargs={"k": 3})` |

---

## On-Disk Storage

Your `.chroma_db/` folder contains:

```
.chroma_db/
  ├── chroma.sqlite3        <- metadata, IDs, documents (SQLite)
  └── <uuid>/
      └── data_level0.bin   <- the actual embedding vectors (HNSW index)
```

> [!IMPORTANT]
> The DB is **persisted automatically** with `PersistentClient` (which LangChain's `Chroma` uses). No manual `.persist()` call is needed in recent versions.

---

## Key Concepts Summary

```mermaid
flowchart TB
    subgraph Your_Pipeline["Your Pipeline"]
        PDF["PDF"] --> Loader["PyPDFLoader"]
        Loader --> Splitter["RecursiveCharacterTextSplitter chunk_size=1000"]
        Splitter --> Chunks["43 Chunks"]
        Chunks --> Embedder["Ollama mxbai-embed-large 1024-dim vectors"]
        Embedder --> DB["ChromaDB Collection: langchain"]
    end

    subgraph Query_Time["At Query Time"]
        Query["What is the Transformer?"] --> QEmbed["Embed Query 1024-dim"]
        QEmbed --> Search["Cosine Similarity against 43 vectors"]
        Search --> Results["Top 3 Chunks"]
    end

    DB -.-> Search
```

| Concept | In Your Example |
|---|---|
| **Vector DB** | ChromaDB at `./.chroma_db` |
| **Collection** | `"langchain"` (auto-named by LangChain) |
| **Records** | 43 chunks from the PDF |
| **Embedding Model** | `mxbai-embed-large` (1024 dimensions) |
| **Distance Metric** | Cosine similarity (default) |
| **Persistence** | SQLite + HNSW index on disk |
