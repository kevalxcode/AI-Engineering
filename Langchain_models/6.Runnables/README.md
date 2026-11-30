# Runnables

- It has 2 types

1) Task Specific Runnables
2) Runnable Primitves


1) Task Specific Runnables
-> There are the core langchain components that have been converted into Runnables so they can be used in Pipelines.
-> Purpose: Perform task specific operations like LLM calls, promptingl, retrieval etc.
-> Example:- 
            ChatOpenAI - Runs an LLM Model
            PromptTemplate - Formats prompts dynamically
            Retriver - retrives relevant documents

2) Runnable Primitives
-> THese are fundamental building blocks for structuring execution logic in AI workflows.
-> Purpose : they help orchestrate execution by defining how different Runnables interact(sequential, parallel, conditionally etc)


i) RunnableSequence:
    - RunnableSequence is sequential chain of runnables in Langchain that executes each step one after another, passing the output of one step as the input to the next.
    - Runnable is the execution contract. RunnableSequence is the mechanism that connects multiple Runnables sequentially.

ii) RunnableParallel
    - RunnableParallel is runnable Primitve that allow multiple runnables to execute in parallel.
    Each runnable receives the same input & process it independetly, producing a dictionary of outputs.
    - Inside it uses the runnableSequence to work

iii)RunnablePassthrough
    - It is a special Runnable primittive that simply returns the input as output without modifying it.