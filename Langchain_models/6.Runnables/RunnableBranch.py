# RunnableBranch
# It is used to control the flow component in Langchain that allow you to conditionally route input data to diff chains or runnalbes based on custom logic

# It evaluates conditions sequentially and executes the Runnable
# associated with the first condition that evaluates to True.

# It functions like an if elif else block for chains - where u define a set of conditions functions each associated with runnables like LLM call, tool calling, prompt chain. The first matching condition is executed, if no condition matches a default runnable is used if provided.
# branch-chain = RunnableBranch(
#     (condition1, runnable1),
#     (condition2, runnable2),
    # default_runnable
    
# )

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_core.runnables import RunnableSequence, RunnableParallel, RunnableBranch, RunnablePassthrough, RunnableLambda


load_dotenv()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    max_tokens=800,
    temperature=1.2
)

parser = StrOutputParser()

def word_count(text):
    print("Word count:", len(text.split()))
    return text

prompt1 = PromptTemplate(
    template="Write a detailed report on {topic}",
    input_variables=["topic"]
)

promp2 = PromptTemplate(
    template="summarize the following text into words \n {text}",
    input_variables=['text']
)

report_gen_chain  = RunnableSequence(prompt1, model, parser)

branch_chain = RunnableBranch(
    (lambda x: len(x.split()) > 1000 , RunnableSequence(promp2, model, parser)),
    RunnablePassthrough()
)

final_chain = RunnableSequence(report_gen_chain, RunnableLambda(word_count), branch_chain, RunnableLambda(word_count))

res = final_chain.invoke({"topic" : "Russia Vs ukraine"})

print("RESPONSE ", res)