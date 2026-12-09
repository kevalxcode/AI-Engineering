import os
from langchain_huggingface import HuggingFaceEmbeddings
from youtube_transcript_api import TranscriptsDisabled, YouTubeTranscriptApi
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.runnables import RunnableSequence, RunnableLambda, RunnablePassthrough, RunnableParallel
from langchain_core.output_parsers import StrOutputParser


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")


model = ChatGroq(
    api_key=api_key,
    model_name="openai/gpt-oss-120b",
    temperature=0.7,
)

# Step 1 : Indexing

# Fetching the youtube video transcript
video_id = "7xTGNNLPyMI"

parser = StrOutputParser()

try:
    api = YouTubeTranscriptApi()
    rows = api.fetch(video_id, languages=['en'])
    # print("Transcipt_list is ", rows)

    full_text = " ".join(snippet.text for snippet in rows)
    # print("full_text is ", full_text)

except TranscriptsDisabled:
    print("Transcripts are disabled for this video.")


llm = ChatGroq(
    api_key=api_key,
    model_name="openai/gpt-oss-120b",
    temperature=0.7,
    max_tokens=1000
)

prompt = PromptTemplate(
    template= """
    You are a helpful assistant that answers questions based on the context provided.
    Answer ONLY with the information present in the context. If the answer is not present in the context, say "I don't know".
    Context: {context}
    Question: {question}
    Answer:""",
    input_variables=["context", "question"]
)

# Step 2 : Splitting the text into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
chunks = splitter.create_documents([full_text])
# print("chunks ", len(chunks) )

# Step 3 : Embeddings of the chunks using HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"}
)

# Step 4 : Vector Store 

vectore_store = FAISS.from_documents(chunks, embeddings)       
# print("vectore_store ", vectore_store.index_to_docstore_id)
# print("vectore_store ", vectore_store.get_by_ids(['94b80d28-48d9-4dea-bdf9-bfa2e15c9e29']))

# Step 5 : Retrieval
retriever = vectore_store.as_retriever(search_type="similarity", search_kwargs={"k": 4})

# # Step 6 : Prompt Template AUgmentation

question = "Can you summarize this video for me"

def format_docs(retrieved_docs):
    return " ".join([doc.page_content for doc in retrieved_docs])

parallel_chain = RunnableParallel({
    'context' : retriever | RunnableLambda(format_docs),
    'question' : RunnablePassthrough()
})

chain = parallel_chain | prompt | llm | parser

res = chain.invoke(question)

print("res: ", res)

# MANUAL CODE

# # retrieved_docs = retriever.invoke(question)

# # context_text = " ".join([doc.page_content for doc in retrieved_docs])

# # final_prompt = prompt.invoke({"context": context_text, "question": question})

# # llm_response = llm.invoke(final_prompt)

# print("LLM Response: ", res)



