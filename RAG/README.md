# What is RAG?
 




- SuperVised Fine Tuning (RAG + Supervise Fine tuning -> RAFT- Retrieval Augumented Fine Tuning.)

Collect Data -> A few hundred thousand carefully curated Examples (prompts -> Defined outputs)
Choose a Method -> Full paramets FT, LoRA/QLoRA (Quantized Low Rank Adaption) or parameter Efficient updates
Train for a few Epochs -> If Full Ft then train all weights or you keep the base weights frozen or partially frozen & update only a small subset when u choose LoRA or QLoRA
Evalute & Safety test -> MEsaure exact match , factuality & hallucination rate against heldout data, red team for safety

- Major issue when wokring with Fine Tunning
 1) Training LLM which cost higher cost
 2) It requires the proper knowledge to do fine tunning 
 3) Everytime i have fine tune when i update the information so its very expensive                             


 
- So we need technique that solve our issue of LLM and also issue that have Supervised fine tunning  

# IN CONTEXT LEARNING
- In context learning is the core capablity of the Model like GPT-3/4 , claude and Llama where the model learns to solve a task purely by seeing examples in the prompt - without updating its weights.

Lets understand what happens like when u ask the question to the LLM then knowledge of LLM is perametric so it try to find the answer what it learn during training and then give the response to the user in the customized way based on how user asked the question.
So by giving the example based learning like using Few shot prompt technique so it learn how to work and give output

An emergent Property is behaviour or ability that suddenly appears in System when it reaches a certain scale or complexity - even though it was not explicitly programmed or expected from the individual components. like this In context learning is the example which not part of specific way to learn llm but it come out and used, Paper is Language Models are Few-Shot Learners. 


Example of RAG :- 

- Now suppose My user is learning the Gradient Descent from my video so now suppose it has doubts in perticular example of tutorial or the topic or term in better way so what we can do like we have chatbot that help user so we send user doubt as query and then give the gradient descent Transcript as Context so we give proper context  + User query to the LLM so it knoq how to answer and give proper personalize answer so user can solve the issue. So this thing consider as RAG.

Query + Context -> Prompt -> LLM -> Response

Example :-  """ You are helpful assistant. Answer the question only from the porvided context. If the context is insufficient, just say u dont know 
{context}
Question: {question} 
"""


# Understanding RAG

- RAG = Information Retrieval + Text Generation 

It divided into 4 steps

- Indexing
- Retrieval
- Augmentation
- Generation


- indxing :- when u create the External  knowledge base and derive the context from it. So creating the External knowledge is called Indexing.
- Retrieval :-  So retrieval is the part where we find the chunks or parts from this external knowledge that will help to answer the User Query bcz we cant send 2 hours long lecture text to LLM so wherever it used in video so it will find that part and give info to LLM , suppose user has doubt on 35 minutues but lecture also talk aboutthat topic on 10 min so this both will go for better context.
- Augmentation :- When we use user query + Context and creating prompt called Augmentation
- Generation :- when we give prompt to LLM and llm uses text capabilities and use in context learning and then answer to query ad give response.
