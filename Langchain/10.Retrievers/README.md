# Retrievers

- A retriever is component in Langchain that fetches relevant documents from data source in response to user's query
- There are multiple types of Retrievers
- All retrievers in langchain are runnables
- Through retrievers i can form a chain and also plugin it to existing chains

It just function type like take user query and fetch the related doucments from data source and give it to user back


- Types of Retrievers

We can categorize it into 2 category

- Data source :-
    Retriever called :- Wikipedia retr. that fetch the releveant articles based on user query frim wikipedia
    Vector store:- It find the data from vec sto, based on the user query
    Archieve Retr :- Finding research paper and give u info
    

So its can categorize based on Data source but underneath its working same


- Search Strategy based Retr :- 

    MMR, Multi query Retr, contextual compression retr. etc 




Lets explore in depth:- 

Wikipedia Retr:-

IT  queries the wiki api to fetch the relevant content for given query
 