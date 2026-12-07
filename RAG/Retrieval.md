# Retrieval

- Retrieval is the real-time process of finding the most relevant pieces of information from pre-built index (created during indexing) based on the user's question
It's asking like which 3-5 chunks is needed for this user query


Job of Retrievar:-

- 1st :- It generate the embedding of user query and use the same embedding model that used to generate chunks
- 2nd :- It search which chunk is closer to user query embedded vector like semantic , complex seacr, MMR, etc technics
- 3rd :- It use Ranking algorithm and rank the results and return the top result chunks which consider as Context


# Augmentation
- Augmentation refers to the step where retrieved documents are combind with the user's query to form a new, enriched prompt for the LLM

# Generation
It is final step where a LLM uses the user's query and the retrieved & augmented context to generate response.