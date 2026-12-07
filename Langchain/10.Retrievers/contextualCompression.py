# The contextual compression retriever is a retriever that uses a base retriever to retrieve documents and then compresses them using a compression chain. The compression chain can be any chain that takes in a list of documents and returns a compressed list of documents. The compression chain can be used to reduce the size of the retrieved documents, which can be useful for reducing the cost of LLM calls or for improving the performance of downstream tasks.

# # How it work
# - Base retriever retrieves documents based on the query.(FAISS, Chroma, etc.)
# - A Compression (LLM) is applied to each document to reduce its size while preserving the most relevant information.
# - The compressor keeps only the most relevant information from the original documents, which can be useful for reducing the cost of LLM calls or for improving the performance of downstream tasks.


from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_classic.retrievers.document_compressors import LLMChainExtractor
from langchain_core.documents import Document
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
import os

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
# Recreate the document objects from the previous data
docs = [
    Document(page_content=(
        """The Grand Canyon is one of the most visited natural wonders in the world.
        Photosynthesis is the process by which green plants convert sunlight into energy.
        Millions of tourists travel to see it every year. The rocks date back millions of years."""
    ), metadata={"source": "Doc1"}),

    Document(page_content=(
        """In medieval Europe, castles were built primarily for defense.
        The chlorophyll in plant cells captures sunlight during photosynthesis.
        Knights wore armor made of metal. Siege weapons were often used to breach castle walls."""
    ), metadata={"source": "Doc2"}),

    Document(page_content=(
        """Basketball was invented by Dr. James Naismith in the late 19th century.
        It was originally played with a soccer ball and peach baskets. NBA is now a global league."""
    ), metadata={"source": "Doc3"}),

    Document(page_content=(
        """The history of cinema began in the late 1800s. Silent films were the earliest form.
        Thomas Edison was among the pioneers. Photosynthesis does not occur in animal cells.
        Modern filmmaking involves complex CGI and sound design."""
    ), metadata={"source": "Doc4"})
]# Create a FAISS vector store from the documents

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-mpnet-base-v2"
)
vectorstore = FAISS.from_documents(docs, embedding_model)

base_retriever = vectorstore.as_retriever(search_kwargs={"k": 5})# Set up the compressor using an LLM

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.6, api_key=api_key)

compressor = LLMChainExtractor.from_llm(llm)# Create the contextual compression retriever

compression_retriever = ContextualCompressionRetriever(
    base_retriever=base_retriever,
    base_compressor=compressor
)# Query the retriever

query = "What is photosynthesis?"

compressed_results = compression_retriever.invoke(query)

for i, doc in enumerate(compressed_results):
    print(f"\n--- Result {i+1} ---")
    print(doc.page_content)



