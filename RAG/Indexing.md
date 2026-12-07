# Indexing

- indexing is process of preparing ur knowledge base so that it can be efficiently searched at query Time.
 
1. Indexing
- Indexing is the process of preparing existing external knowledge in a searchable format so that relevant information can be efficiently retrieved later.
- Suppose we have a 2-hour YouTube lecture that we want to use as our external knowledge source.
- We extract the transcript using a document loader.
- Using a text splitter, we divide the transcript into 100 smaller chunks.
- Using an embedding model, we convert each chunk into a numerical vector.
- We store and index these vectors along with their associated text and metadata using FAISS or ChromaDB.
- Now our external knowledge base is ready for retrieval.
- Indexing is typically performed once initially and again when the underlying data changes, not for every user query.

Ex :- i)Load the doucment inside memeory through the Pypdfloader, youtuberLoader etc from where it saved like from amazon s3
        ii) Text chunking :- split the doucmebnt into small chunks with semantically meaningfull chunks
            ex:- RecursivecharacterTextSplitter, MarkdownheaderTextSpliter, SemanticChunker
        iii) Embedding Generation : Convert each chunk into a dense vector - embedding that capture its meaning
            ex : Openaiembedding, sentenceTransfomerEmbedding, instructionEmbedding etc
        iv) Storage in vectors along with original chunk text + metadata in a vector db 
        ex :- Local : FAISS, Chroma
              Cloud : Pinecode, weaviate, Milvus, Qdrant

  
