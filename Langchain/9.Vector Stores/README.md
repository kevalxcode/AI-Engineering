# Vector Store basic
- The vector database finds similar movies. Your ranking algorithm determines which movies are more suitable for the user.


- Three concepts you should remember
Approach	  Main question
Content-based  filtering	       Which movies are similar to movies the user likes?
Collaborative  filtering	       What do users with similar interests enjoy?
Hybrid        r ecommendation    How can we combine content similarity and user behaviour?

4. Concepts you have discovered so far
Your reasoning	                    Industry concept
Compare movie meanings	                  Semantic similarity
Check watch history	                      Personalization
Recommend by country	                  Context-aware recommendation
Ask for favourite genres	              Cold start solution
Observe likes and dislikes	               Explicit feedback
Observe watch duration	                   Implicit feedback
Recommend known preferences	               Exploitation
Introduce unfamiliar movies         	    Exploration
Combine different recommendation signals 	Hybrid recommendation



- Vector store is system designed to store and retrieve data respresented as numerical vectors

# key features

Storage - Ensure that vectors and their associated metadata like MovieID and other related information u want to retined, and also it give the feature of whether in-memory (RAM) for quick lookups or on-disk (Hard Drive) for durability and large scale use.
- IT means once u close the laptop or machine the vector it genrated gone and if big project u want that the embediding that geenrated should be store for the long term then u can store it inside the hard drive. It totally depends on the usecase.


Similarity Search - It helps to retrives the Vectors most similar to query vector (user query/Asked query). 

Indexing - Indexing means creating an additional data structure that helps you find information without searching through every record.

- CRUD Operation - Manage the lifecycle of data - Adding new vectors, reading them updating existing entries, removing outdated vectors.


# Use Case

- Semantic Search
- RAG
- Recommender Systems
- Image/ multimedia search. 



# Vector Store vs Vector Database

-  Vectore is system where it do Store the Data & Retrive the Data
- If we add distributed arch, backup & recall, ACID transaction, concurancy, metadata filtering, scaling, clustering, authentication so it becomes VECTOR DATABASE -> Vector store + DB 


# Chroma Vector Store
- chroma is lightweight opensource vector db that is especially friendly for local dev & small to medium scale production needs. 

# Vector Indexing (IVF):
#
# Groups nearby vectors into clusters to avoid
# searching the entire vector database.
#
# Centroid:
# Representative center of a cluster.
#
# nprobe:
# Number of closest clusters to search.
#
# Higher nprobe:
# - Generally better retrieval recall.
# - More computation.
# - Higher search latency.
#
# Lower nprobe:
# - Faster search.
# - May miss relevant vectors.