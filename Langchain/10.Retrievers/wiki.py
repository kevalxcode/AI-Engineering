import wikipedia
from langchain_community.retrievers import WikipediaRetriever

wikipedia.set_user_agent(
    "Learning/1.0 (contact: developer@example.com)"
)

retriever = WikipediaRetriever(
    top_k_results=2,
    lang="en"
)

docs = retriever.invoke("the geopolitical history of india and pakistan from the perspective of a chinese")

print("Total documents:", len(docs))

if docs:
    print(docs[0].page_content)
else:
    print("No documents found")