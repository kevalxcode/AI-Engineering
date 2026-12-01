# Length-based text splitting:
#
# Splits large text into smaller chunks based on length.
# CharacterTextSplitter measures length in characters
# by default.
#
# Advantages:
# - Simple and fast.
# - Easy to implement.
#
# Disadvantages:
# - Can break words and sentences.
# - Can lose semantic context between chunks.
#
# Chunk overlap:
#
# Repeats a portion of the previous chunk in the
# next chunk to reduce context loss.
#
# Overlap does not increase the configured chunk size.
# It increases duplicated content and can increase
# the total number of chunks.
#
# Trade-offs:
# - Better continuity between chunks.
# - Increased embedding and storage costs.
# - Potentially redundant retrieval results.
#
# 10-20% overlap is a starting heuristic, not a rule.
#
# split_text():
# str -> list[str]
#
# split_documents():
# list[Document] -> list[Document]
# Preserves source metadata.

from langchain_text_splitters import CharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("../books/testingPDF.pdf")

docs = loader.load()

splitter = CharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=0,
    separator=''
)
text = """ Long corpus......."""

# res = splitter.split_text(text)
res = splitter.split_documents(docs)

print(res[0].page_content)


