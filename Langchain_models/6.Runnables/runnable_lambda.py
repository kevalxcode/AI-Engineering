# RunnableLambda

# RunnableLambda is a LangChain primitive that allows us to integrate
# custom Python functions into an AI pipeline.

# It is useful for data transformation, API calls, filtering,
# validation, and post-processing within a LangChain workflow.

# Basically, it converts a regular Python function into a Runnable,
# making it compatible with standard methods like invoke() and batch().

# Once converted, it can be composed with other Runnables using
# RunnableSequence, RunnableParallel, or LCEL (| operator).


from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough, RunnableSequence
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    max_tokens=500,
    temperature=1.2
)

parser = StrOutputParser()

prompt1 = PromptTemplate(
    template="Generate a Joke about {topic}",
    input_variables=["topic"]
)

# promp2 = PromptTemplate(
#     template="Generate a linkdin post about {topic}",
#     input_variables=["topic"]
# )

def word_count(word):
    return len(word)

joke_gen_chain = RunnableSequence(prompt1, model, parser)

parallel_chain = RunnableParallel({
    "JOKE": RunnablePassthrough(),
    "WORD_COUNT" : RunnableLambda(word_count)
}) 


final_chain = RunnableSequence(parallel_chain, joke_gen_chain)

res = final_chain.invoke({"topic" : "AI"})

print("RESPONSE ", res)


# def word_counter(word):
#     return len(word)

# res = RunnableLambda(word_counter)


# print(res.invoke("Testing agent"))

