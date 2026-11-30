from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableSequence

# RunnableSequence doesn't just execute tasks one by one. The output of task 1 becomes the input of task 2.

load_dotenv()


prompt1 = PromptTemplate(
    template="Write a joke about {topic}",
    input_variables=['topic']
)

model = ChatGroq(
    model="openai/gpt-oss-120b",
    max_tokens=1000,
    temperature=1.3
)

parser = StrOutputParser()

prompt2 = PromptTemplate(
    template="Explain the following joke \n {joke}",
    input_variables=['joke']
)


chain = RunnableSequence(prompt1, model, parser, prompt2, model, parser)

res = chain.invoke({'topic' : 'AI'})

print("res ", res)

