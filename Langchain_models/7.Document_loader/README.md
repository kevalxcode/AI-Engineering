# Document Loader

- It is used when working with RAG based application. 
- Rag is technique that combines information retriebval with lanhgugae generation, where a model retrivbes re;evant documents from a knowledge base & then uses them as context to generate accurate and grounded responses.
- Benifits
1. Use of up-to-date information
2. Better privacy
3. No limit of document size

Base of Rag
- Document loader
- Text splitter
- Vector Database
- Retrievers



1) Document Loader
- TextLoader
- PyPDFLoader
- WebBaseLoader
- CSVLoader


- Document Loaders are components in langchain used to load ata from the various souirces into a standardized format (usually document objects) which can then used for chunking, embedding , retrival and generation.


i. TextLoader
- TextLoader is simple & commanly used document loader in langchain that reads plain text file and converts them into langchain document objects.