# Multi query Retriever
# Multi query retriever is a type of retriever that allows you to perform multiple queries on a single document or set of documents. It is useful when you want to extract different pieces of information


from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_classic.retrievers.multi_query import MultiQueryRetriever

# import logging

# logging.basicConfig(level=logging.INFO)

# logging.getLogger(
#     "langchain_classic.retrievers.multi_query"
# ).setLevel(logging.INFO)

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing")

# Relevant health & wellness documents
all_docs = [
    Document(page_content="Regular walking boosts heart health and can reduce symptoms of depression.", metadata={"source": "H1"}),

    Document(page_content="Consuming leafy greens and fruits helps detox the body and improve longevity.", metadata={"source": "H2"}),

    Document(page_content="Deep sleep is crucial for cellular repair and emotional regulation.", metadata={"source": "H3"}),

    Document(page_content="Mindfulness and controlled breathing lower cortisol and improve mental clarity.", metadata={"source": "H4"}),

    Document(page_content="Drinking sufficient water throughout the day helps maintain metabolism and energy.", metadata={"source": "H5"}),

    Document(page_content="The solar energy system in modern homes helps balance electricity demand.", metadata={"source": "I1"}),

    Document(page_content="Python balances readability with power, making it a popular system design language.", metadata={"source": "I2"}),
    
    Document(page_content="Photosynthesis enables plants to produce energy by converting sunlight.", metadata={"source": "I3"}),

    Document(page_content="The 2022 FIFA World Cup was held in Qatar and drew global energy and excitement.", metadata={"source": "I4"}),

    Document(page_content="Black holes bend spacetime and store immense gravitational energy.", metadata={"source": "I5"}),
]

# Initialize OpenAI embeddings
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vectorStore = FAISS.from_documents(
    documents=all_docs,
    embedding=embedding_model
)
llm = ChatGroq(
    model="openai/gpt-oss-120b",    
    api_key=api_key,
    temperature=0.7
)
# Retrievers
similarity_retriever = vectorStore.as_retriever(search_type="similarity", search_kwargs={"k": 3})

multiquery_retriever = MultiQueryRetriever.from_llm(
    retriever=similarity_retriever,
    llm=llm
)

# Query
query = "How to improve energy levels and maintain balance?"

# retrieve res
# similarity_results = similarity_retriever.invoke(query)
multiquery_results = multiquery_retriever.invoke(query)

for i, doc in enumerate(multiquery_results):
    print(f"\n--- Multi-Query Result {i+1} ---")
    print(doc.page_content)

# from langchain_classic.retrievers.multi_query import (
#     DEFAULT_QUERY_PROMPT
# )
# import inspect

# print(inspect.getsource(
#     MultiQueryRetriever.from_llm
# ))

# print("Default prompt",DEFAULT_QUERY_PROMPT.template)