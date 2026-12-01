from langchain_text_splitters import RecursiveCharacterTextSplitter

text = """
1. Generative AI is a technology that creates new content using artificial intelligence.
2. Gen AI can generate images from text prompts.
3. AI tools can create realistic videos automatically.
4. ChatGPT helps users generate human-like text.
5. AI image generators transform ideas into digital artwork.
6. Generative AI can create music and sound effects.
7. AI video generation is changing content creation.
8. Text-to-video tools convert written prompts into videos.
9. AI can generate realistic animations and visual effects.
10. Generative AI helps creators save time.
11. AI models learn patterns from large datasets.
12. Prompt engineering improves AI-generated results.
13. AI can generate professional-looking thumbnails.
"""


splitter = RecursiveCharacterTextSplitter(
    chunk_size = 83,
    chunk_overlap=0
)

chunks = splitter.split_text(text)

print("chunks is " , chunks)


# Spliting the Python code file 

splitter = RecursiveCharacterTextSplitter.from_language(
    language=Language.PYTHON,
    chunk_size=300,
    chunk_overlap=0 
)

# RecursiveCharacterTextSplitter
#
# RecursiveCharacterTextSplitter is a text splitter in LangChain
# that splits large text into smaller chunks while trying to
# preserve the natural structure and context of the text.
#
# Unlike simple character-based splitting, it uses multiple
# separators in a hierarchical order.
#
# Default separators:
# ["\n\n", "\n", " ", ""]
#
# 1. "\n\n" -> Splits by paragraphs.
# 2. "\n"   -> Splits by lines.
# 3. " "    -> Splits by words (spaces).
# 4. ""     -> Splits by individual characters.
#
# If a piece of text is too large for the configured chunk size,
# it recursively tries the next separator.
#
# It also merges smaller pieces together wherever possible
# without exceeding the configured chunk size.
#
# The main purpose is to reduce unnecessary breaking of words,
# sentences and paragraphs and preserve meaningful context.


# Parameters:
#
# 1. chunk_size:
#    Maximum target size of each chunk.
#    By default, size is measured in characters, not words or tokens.
#    Every chunk does not necessarily have the same size.
#
# 2. chunk_overlap:
#    Target amount of content repeated between consecutive chunks
#    to reduce context loss.
#
#    Unlike character-level splitting, the exact overlap is
#    not guaranteed because it depends on the separators
#    and the size of the individual splitting units.
#
#    Actual overlap can even be zero.
#
# 3. separators:
#    A list of separators that determines the priority
#    of text splitting.
#
# 4. length_function:
#    Determines how the length of text is calculated.
#    By default, it uses Python's len() function.


# Advantages:
#
# - Preserves natural text structure better than fixed-length splitting.
# - Reduces unnecessary word and sentence breaking.
# - Can improve the semantic quality of chunks.
# - Can improve embedding and retrieval quality in RAG.
# - Suitable for general text-based documents.


# Limitations:
#
# - Exact chunk overlap is not guaranteed.
# - Chunk sizes may vary.
# - Can still break sentences and words when necessary.
# - Does not actually understand the semantic meaning of text.
# - Requires proper chunk size and overlap configuration.