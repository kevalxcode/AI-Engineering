# WebBaseloader is doucmnet loader in langchain used to load & extract content from web pages URLs
#  it uses Beautifulsoup undr the hood to parse html and extract visible text
# it used in blogs, new articles, public websites where the content is primarily text based and static
# it doesnt handle js heavy pages for it use SeleniumURLLoader 


from langchain_community.document_loaders import WebBaseLoader
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq

load_dotenv()

loader = WebBaseLoader("https://react.dev/learn")

docs = loader.load()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    max_tokens=500,
    temperature=1.2
)

parser = StrOutputParser()

prompt1 = PromptTemplate(
    template="""
    Answer the following question based only on the provided text.

    Question: {question}

    Text: {textFile}

    If the answer is not available in the text, say you don't know.
    """,
    input_variables=["question", "textFile"],
    validate_template=True
)

chain = prompt1 | model | parser

res = chain.invoke({
    "question": "Can you explain creating and nesting components?",
    "textFile": docs[0].page_content
})

print("RES:", res)
