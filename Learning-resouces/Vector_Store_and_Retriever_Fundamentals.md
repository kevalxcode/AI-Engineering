# Vector Store and Retriever — End-to-End Fundamentals

> Learning goal: Understand the actual data flow and responsibilities of each component, rather than memorizing LangChain methods.

Imagine we are building a real application where employees can search company documents based on meaning. First, understand the vector store itself, then understand why a retriever is useful.

## 1. Create the documents

```python
from langchain_core.documents import Document

documents = [
    Document(page_content="Employees receive 18 paid leaves annually."),
    Document(page_content="Employees can work remotely twice a week."),
    Document(page_content="Employees are eligible for paid leave after six months.")
]
```

Why do we need `Document`?

LangChain uses a common structure to represent textual content and associated metadata. A Document contains `page_content`, `metadata`, and an optional `id`.

In a real application, you would not necessarily write these documents manually. You could get them from PDFs using `PyPDFLoader`, from websites using `WebBaseLoader`, or from text files using `TextLoader`.

Both manual creation and document loading can produce the same data type: `list[Document]`.

At this point, we have text, not embeddings.

## 2. Initialize the embedding model

```python
from langchain_huggingface import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
```

You have selected a pretrained model that converts text into 384-dimensional vectors. This means every output embedding contains 384 numerical coordinates.

You have not converted your documents yet. You have only initialized the model.

## 3. Create the vector store

For new projects, use the standalone Chroma integration:

```bash
pip install langchain-chroma langchain-huggingface sentence-transformers
```

```python
from langchain_chroma import Chroma

vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embedding_model,
    collection_name="company_policies"
)
```

Understand what you are telling the Chroma integration:

- `documents`: This is the information I want to store.
- `embedding`: Use this model to convert my text into vectors.
- `collection_name`: Store this information inside this named collection.

Internally, the integration extracts the text and calls the embedding model's `embed_documents()` method, then stores the resulting vectors with their corresponding text, IDs and metadata in Chroma.

```mermaid
flowchart TD
    A[3 Document objects] --> B[Embedding model: embed_documents]
    B --> C[3 vectors, each 384 dimensions]
    C --> D[(ChromaDB: company_policies)]
    A -->|Text and metadata| D
```

Conceptually, the stored records look like this:

| Document | Original text | Embedding |
|---|---|---|
| 1 | Employees receive 18 paid leaves annually. | `[0.82, 0.34, ..., 0.56]` |
| 2 | Employees can work remotely twice a week. | `[0.21, 0.76, ..., 0.12]` |
| 3 | Employees are eligible for paid leave after six months. | `[0.79, 0.38, ..., 0.51]` |

The numerical values above are illustrative, not actual generated embeddings.

Now your data has been stored. This is part of **document ingestion**.

## 4. What is the `vectorstore` variable?

Think about interacting with MongoDB in JavaScript:

```javascript
const collection = db.collection("employees");

collection.find();
collection.insertOne(employee);
collection.deleteOne({ id: 101 });
```

The `collection` variable allows you to interact with the database.

Similarly, `vectorstore` contains a Chroma class instance through which you can interact with ChromaDB.

| Method | Purpose |
|---|---|
| `from_documents()` | Create a vector store interface and embed and store initial documents |
| `add_documents()` | Add more documents |
| `similarity_search()` | Find semantically similar documents |
| `similarity_search_with_score()` | Return documents together with distance scores in Chroma (lower distance generally means closer) |
| `delete()` | Remove stored records |
| `as_retriever()` | Create a configured retriever |

Do not memorize these methods. Understand why they exist and when you would need them.

## 5. What is `similarity_search()`?

Now an employee asks:

```python
query = "How many paid holidays do I get?"

results = vectorstore.similarity_search(
    query,
    k=2
)
```

Here, `k=2` means return up to two matching documents.

The actual flow:

```mermaid
flowchart TD
    A[User question: How many paid holidays do I get?] --> B[Embedding model: embed_query]
    B --> C[384-dimensional query vector]
    C --> D[(ChromaDB: search existing vectors)]
    D --> E[Return up to 2 Document objects]
```

For understanding, imagine the following similarity ranking:

| Document | Illustrative similarity | Selected? |
|---|---:|---|
| Employees receive 18 paid leaves annually. | 0.96 | Yes |
| Employees are eligible for paid leave after six months. | 0.87 | Yes |
| Employees can work remotely twice a week. | 0.24 | No |

These are hypothetical similarity scores, not actual Chroma distance scores or measured results. The actual ranking depends on the model, index and distance metric.

The result is a `list[Document]`, not an LLM-generated answer.

```python
for doc in results:
    print(doc.page_content)
```

You have searched your database based on meaning instead of exact keywords. This is **semantic search**.

## 6. Now, why do we need a Retriever?

You already have a working semantic search application without a retriever:

```python
vectorstore.similarity_search("Paid leaves?", k=2)
vectorstore.similarity_search("Remote work?", k=2)
vectorstore.similarity_search("Leave eligibility?", k=2)
```

But suppose you want to configure your search behaviour once and reuse it whenever a user asks a question.

```python
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 2}
)
```

You are essentially telling LangChain:

> Whenever I use this retriever, search this particular vector store and return up to two relevant documents.

Now simply write:

```python
retriever.invoke("Paid leaves?")
retriever.invoke("Remote work?")
retriever.invoke("Leave eligibility?")
```

You no longer need to provide `k=2` for every request.

With this default similarity-search configuration, `retriever.invoke(query)` delegates to the vector store's similarity search. Creating the retriever does not generate new embeddings or duplicate the database.

The retriever implements LangChain's Runnable interface, so it also supports operations such as `invoke()`, `batch()` and LCEL chain composition.

## 7. What does holding a reference mean?

Consider your JavaScript fundamentals:

```javascript
const database = {
    name: "company_policies"
};

const retriever = {
    database: database,
    k: 2
};

console.log(retriever.database === database); // true
```

You haven't created another database. You have created another object that refers to the existing database.

The same fundamental concept applies to the LangChain `VectorStoreRetriever` object. You can verify it:

```python
print(type(retriever))
print(retriever.search_type)    # similarity
print(retriever.search_kwargs)  # {'k': 2}
print(retriever.vectorstore is vectorstore)  # True
```

For example, you can create two retrievers:

```python
retriever1 = vectorstore.as_retriever(search_kwargs={"k": 2})
retriever2 = vectorstore.as_retriever(search_kwargs={"k": 5})
```

```mermaid
flowchart TD
    A[Retriever 1: k = 2] --> C[(Same vector store)]
    B[Retriever 2: k = 5] --> C
    C --> D[Same documents, embeddings and collection]
```

They are two different retriever objects using the same vector store, with different search configurations. If the database contains only three documents, the second retriever can return at most three, even if `k=5`.

## 8. Complete real-world flow — most important section

A real RAG application has two separate phases: **document ingestion** and **query-time retrieval and generation**.

### Phase 1 — Document ingestion

This happens when you initially populate or update your knowledge base, not for every user question.

```mermaid
flowchart TD
    A[Company PDFs] --> B[Document Loader]
    B --> C[Text Splitter]
    C --> D[Embedding Model]
    D --> E[(Store in ChromaDB)]
```

| Stage | Responsibility | Output |
|---|---|---|
| Company PDFs | Original information | PDF files |
| Document Loader | Extract text and metadata | `list[Document]` |
| Text Splitter | Divide documents into useful chunks | `list[Document]` |
| Embedding Model | Convert each chunk into a vector | One embedding per chunk |
| Vector Store | Store text, vectors, IDs and metadata; maintain index | Searchable knowledge base |

For example, suppose you create 10,000 chunks. With a 384-dimensional embedding model, you generate 10,000 vectors, each containing 384 values. Those document vectors are stored for future searches.

### Phase 2 — Retrieval and generation

This happens whenever a user asks a question.

```mermaid
flowchart TD
    A[User question] --> B[Retriever]
    B --> C[Generate question embedding]
    C --> D[(Search existing ChromaDB)]
    D --> E[Return relevant Document objects]
    E --> F[Format retrieved text as context]
    A --> G[Prompt: question and context]
    F --> G
    G --> H[LLM]
    H --> I[Generate final answer]
```

| Stage | Responsibility | Output |
|---|---|---|
| User question | Ask for information | String |
| Retriever | Apply configured search strategy | Delegates search to vector store |
| Embedding model | Embed the new question | One query vector |
| Vector store | Search already stored vectors | Relevant documents |
| Context formatting | Extract and combine retrieved text | Context string |
| Prompt + LLM | Answer using the question and relevant context | Generated answer |

Notice that you do **not** need to load the PDFs, split them and regenerate all document embeddings every time someone asks a question. You reuse the previously stored information.

For a real application that must survive process restarts, configure persistent storage or use a running database service. The earlier example does not configure persistence. For local persistence, the Chroma integration supports `persist_directory="./chroma_db"`. On restart, open the existing collection with the compatible embedding model rather than calling `from_documents()` repeatedly to insert the same records.

### End-to-end example

**Stored document:** Employees receive 18 paid leaves annually.

**User question:** How many paid leaves do I get each year?

1. The retriever receives the user's question.
2. The vector store integration uses the embedding model to generate the question embedding.
3. Chroma searches the existing document vectors using its configured search metric and index.
4. It returns relevant Document objects.
5. The application extracts the text and puts it in the prompt along with the question.
6. The LLM generates an answer based on that context.

**Possible answer:** According to the company policy, employees receive 18 paid leaves annually.

The policy describes annual entitlement, not necessarily the employee's personal remaining balance. For a personal balance, retrieve the authorized employee data from the appropriate business database.

## 9. Remember these five lines

| Component | Responsibility |
|---|---|
| Document | Represents textual information and metadata |
| Embedding model | Converts text into vectors |
| Vector store | Stores, indexes and searches vectors |
| Retriever | Provides a standardized, configurable interface for retrieving documents |
| LLM | Generates an answer using retrieved documents |

**The vector store performs the search. The vector-store-backed retriever tells it how to search. The LLM uses the search results to answer.**

Not every retriever requires a vector store. For example, Wikipedia retrieval and BM25 keyword retrieval can use other data sources and search mechanisms.

## 10. Conceptual self-test

Suppose your application has already stored 10,000 company documents in ChromaDB.

A user asks a question, and you execute:

```python
results = retriever.invoke("What is the leave policy?")
```

At this point, what gets converted into an embedding: all 10,000 documents again, or only the user's new question?

Explain the flow in your own words. No need to remember any syntax.

### Answer (read after attempting)

Only the new question needs to be embedded during this ordinary vector-store retrieval operation. The document vectors were generated during ingestion and are already stored. The retriever delegates the search to the existing vector store, which compares the query embedding with stored embeddings and returns relevant documents. The application can then pass their text, along with the question, to the LLM.

---

Learning material note: This is the preceding explanation converted into Markdown, with Mermaid diagrams replacing the chat's visual layouts. Small clarifications about persistence, distance scores, and context formatting are included to avoid misunderstandings in a real-world implementation. Code snippets illustrate the flow and have not been executed against your local environment.
