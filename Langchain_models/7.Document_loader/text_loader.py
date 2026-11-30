# i. TextLoader
# - TextLoader is simple & commanly used document loader in langchain that reads plain text file and converts them into langchain document objects.

from langchain_community.document_loaders import TextLoader
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

loader = TextLoader("text_file.txt", encoding="utf-8")

docs = loader.load()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    max_tokens=500,
    temperature=1.2
)

parser = StrOutputParser()

prompt1 = PromptTemplate(
    template="Can you write the summary based on following text file \n {textFile}",
    input_variables=["textFile"]
)

chain = prompt1 | model | parser

res = chain.invoke({"textFile" : docs[0].page_content})

print("The final response is:- ", res)