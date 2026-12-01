# Text Splitting
- Text splitting is the process of breaking large chunks of text like artciles, PDFs, html pages or books into smaller, managebale piece (chunks) that an LLM can handle Effectively.
- Optimizing Computational resources :- Working with smaller chunks of text can be more memory-efficient and allow for better parallelization of processing tasks.

# Chunks
- Many embedding models & language models have maximum input size constraints, splitting allows us to process documents that would otherwise exceed there limits

- Downstream tasks - Text splitting improves nearly every LLM powered task

Task
Embedding - short chunks yield more accurate vectors
Semantic Search - Search results points to focused info, not noise
Summarization - Prevents hallunction and topic drift

4 Types
- Length Based
- Text Structure Based
- Document Structure Based
- Semantic Meaning Based