import wikipedia
from langchain_community.retrievers import WikipediaRetriever
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

wikipedia.set_user_agent(
    "Learning/1.0 (contact: developer@example.com)"
)

wiki_retriever = WikipediaRetriever(
    top_k_results=5,
    lang="en"
)

query = "What is Microservices?"

documents = wiki_retriever.invoke(query)


splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = splitter.split_documents(documents)


embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-mpnet-base-v2"
)

vectorstore = FAISS.from_documents(
    documents=chunks,
    embedding=embedding_model
)

retriever = vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 4,
        "fetch_k": 20,
        "lambda_mult": 0.5
    }
)

question = """
What are the advantages and disadvantages
of microservices architecture?
"""

results = retriever.invoke(question)

for doc in results:
    print(doc.page_content)
    print("----------------")

# print("Documents:- ", documents)