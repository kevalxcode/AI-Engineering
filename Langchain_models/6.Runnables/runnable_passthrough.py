from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_core.runnables import RunnableSequence, RunnableParallel, RunnablePassthrough

load_dotenv()

passthrough = RunnablePassthrough()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    max_tokens=500,
    temperature=1.2
)

parser = StrOutputParser()

prompt1 = PromptTemplate(
    template="Generate a joke about {topic}",
    input_variables=["topic"]
)

prompt2 = PromptTemplate(
    template="Explain the following joke \n {topic}",
    input_variables=["topic"]
)

joke_gen_chain = RunnableSequence(prompt1, model, parser)

parallel_chain = RunnableParallel({
    'JOKE' : passthrough,
    'EXPLANATION': RunnableSequence(prompt2, model, parser)
})

# final_chain = joke_gen_chain | parallel_chain
final_chain = RunnableSequence(joke_gen_chain , parallel_chain)

res = final_chain.invoke({"topic" : "AI"})

print(res)
