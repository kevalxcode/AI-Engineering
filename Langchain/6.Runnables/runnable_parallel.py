from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableSequence, RunnableParallel

load_dotenv()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    max_tokens=500,
    temperature=1.2
)


prompt1 = PromptTemplate(
    template="Generate a tweet about {topic}",
    input_variables=["topic"]
)

promp2 = PromptTemplate(
    template="Generate a linkdin post about {topic}",
    input_variables=["topic"]
)

parser = StrOutputParser()

parallel_chain = RunnableParallel({
    "tweet": RunnableSequence(prompt1, model, parser),
    "linkdin": RunnableSequence(promp2, model, parser)
})

res = parallel_chain.invoke({"topic" : "AI"})

print("tweet", res["tweet"])
print("\n linkdin", res["linkdin"])

