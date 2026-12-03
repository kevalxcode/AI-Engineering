# Maximal Marginal Relevance MMR
# MMR is a technique used in information retrieval and recommendation systems to balance relevance and diversity in the results. It aims to select items that are both relevant to the user's query and diverse from each other, reducing redundancy in the results.

#  How MMR Works:-
# Pickig the most relevant item to the query.
# Then, for each subsequent item, it considers both its relevance to the query and its similarity to the items already selected. The goal is to choose items that are relevant but also different from what has already been chosen.


# from langchain_community.retrievers import MMRRetriever
from xml.dom.minidom import Document

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-mpnet-base-v2"
)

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

vectorstore = FAISS.from_documents(
    documents=documents,
    embedding=embedding_model
)

retriever = vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 3,
                   "lambda_mult": 0.5,
                   "fetch_k" : 10
                   }
)

query = "What is langchain?"

res = retriever.invoke(query)

print("Total documents:", len(res))
# print("Received documents:")
for doc in res:
    print("-", doc.page_content)
