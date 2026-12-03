# Vector store is most common type of retr that lets u search and fetch documents from a vector store based on semantic similarity using vector embeddings.
#   It is a type of retriever that uses vector representations of documents to perform similarity searches. Vector stores are commonly used in applications such as information retrieval, recommendation systems, and natural language processing tasks.

from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

# Step 1: Your source documents
documents = [
    Document(
        page_content="LangChain helps developers build LLM applications easily."
    ),
    Document(
        page_content=(
            "Chroma is a vector database optimized for LLM-based search."
        )
    ),
    Document(
        page_content="Embeddings convert text into high-dimensional vectors."
    ),
    Document(page_content="OpenAI provides powerful embedding models."),
]

# Step 2: Initialize embedding model
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Step 3: Create Chroma vector store in memory
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embedding_model,
    collection_name="my_collection",
)

print("VectorStore", vectorstore)
# Step 4: Convert vectorstore into a retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

query = "What is Chroma used for?"
results = retriever.invoke(query)

for i, doc in enumerate(results):
  print(f"\n--- Result {i+1} ---")
  print(doc.page_content)
# READ :-Vector_Store_and_Retriever_Fundamentals.md