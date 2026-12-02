# GhostPractice — AI Engineering & Machine Learning Fundamentals

**Claude Code handoff | Learning record, curriculum, implementation brief and assessment bank**  
Prepared from our available learning conversation through 2 December 2026.

## How to use this file

Give this entire Markdown file to Claude Code in the GhostPractice repository. It is a consolidated, technically corrected record of the learning conversation, not a byte-for-byte export of every chat message. Part I is the conversation-derived learning material (questions, explanations, misconceptions and exercises). Part II expands the scope into a proposed ML/AI engineering curriculum, including subjects not yet asked about. Part III is an implementation and quality-assurance brief. Part IV contains references. Do not mark proposed subjects as mastered. Do not invent measurements, embedding values, source citations, or claim that example code was executed when it was not.

---

# PART I — What we learned and why it matters

## 0. Learner profile and teaching contract

I am a JavaScript/full-stack developer learning Python, LangChain and AI engineering. I use AI coding agents to implement projects, but want to understand their implementations, debug them independently, explain trade-offs in interviews and design reliable systems. I am currently studying fundamentals with CampusX. I want GhostPractice to teach the transferable concepts behind the libraries, not become a copy of a LangChain API reference.

I learn best when a concept is explained with a small concrete example first, followed by actual data flow, then the under-the-hood mechanism and production implications. Compare Python to JavaScript when helpful. Explain one doubt at a time; don't overload a basic question with a giant syllabus. Ask genuine open-ended questions and let me attempt answers before revealing the solution. Correct me respectfully and specifically, including when only part of my answer is correct. Weekly cumulative tests, coding exercises without AI first, and scenario-driven engineering questions should help me build independent recall.

The learning objective is **AI application engineer with strong ML literacy**, not necessarily an ML research scientist. Do not imply ML fundamentals are irrelevant because AI can write code. I should be able to implement a few small primitives myself (mean pooling, cosine similarity, simple ranking, evaluation metrics) and use libraries for complex trained systems. The deeper math should be accessible as an optional layer.

## 1. Prerequisite programming concepts — previous learning record

### Functions, closures and composition

- A first-class function is a value that can be passed, stored and returned. A higher-order function receives a function or returns one. A closure retains access to its lexical environment; returning an inner function is a common pattern, not a requirement.
- Lexical scope tells us where bindings can be accessed; an execution context tracks execution of code; the call stack tracks active calls.
- JavaScript `createApiClient(baseURL)` can return an async function that captures `baseURL`. A Python closure similarly captures a binding.
- A chain can be expressed as functions in sequence: feed each function's output into the next. This is a mental model of composition, not an exact internal recreation of LangChain.

```javascript
const createChain = (...fns) => async (input) => {
  let value = input;
  for (const fn of fns) value = await fn(value);
  return value;
};
```

### Runnable / LCEL

Runnable is a common execution/composition interface. `invoke`, `batch`, `stream`, and asynchronous variants expose different execution modes. `RunnableSequence` feeds output to the next stage. `RunnableParallel` gives the same input to multiple branches and combines outputs by named keys. `RunnableLambda` wraps a Python callable. `RunnablePassthrough` returns its immediate input; `.assign()` augments a dictionary. `RunnableBranch` selects the first matching branch or the default once per invocation. LCEL is a composition syntax, not an extra Runnable; Python `|` can be implemented through operator overloading.

Important data-flow example: `prompt | model | parser` transforms input dictionary -> prompt value -> AIMessage -> string. A parallel branch attached after that receives the string. A parallel branch attached first receives the original dictionary. `len(dict)` counts keys, not words. `len(text.split())` counts whitespace-separated words. Returning a word count from an intermediate stage changes the data type; printing the count and returning the original text preserves the chain's text input.

Parallelism analogy: `Promise.all` waits for multiple promises, but starting work and waiting for it are different. `await fetch(a); await fetch(b)` starts requests sequentially. Starting both fetches before awaiting allows overlap. An unhandled branch exception may fail a parallel invocation; it need not cancel all remaining work. Use explicit retries, timeouts and safe result wrappers as required. `Promise.allSettled` is a useful analogy for collecting individual failure statuses. A branch does not loop until a condition changes; use a bounded loop or graph for repeated summarization. An LLM instruction to output fewer than N words is not a guarantee.

**Teach-back:** Trace exact types through a sequence, then a parallel branch, then a prompt. Why does a `RunnableBranch` that summarizes text once not guarantee the final result is below a word limit?

## 2. Document loaders — loading versus processing

A document loader reads a data source and returns standardized LangChain `Document` objects. A document has `page_content` (string), `metadata` (dictionary) and optionally an ID. A loader is not a converter that needs to be chained with another loader. `TextLoader`, `PyPDFLoader`, `WebBaseLoader` are alternatives for different source types.

```python
from langchain_community.document_loaders import TextLoader
loader = TextLoader('text_file.txt', encoding='utf-8')
docs = loader.load()
print(type(docs))                  # list
print(type(docs[0]))               # Document
print(type(docs[0].page_content))  # str
print(docs[0].metadata)
```

`TextLoader` normally returns one Document for one file; `PyPDFLoader` in page mode returns one Document per page. Metadata can identify the page and file. Page indexes generally start at zero. PDF loading is not text chunking. Scanned PDFs require OCR or another suitable extraction strategy; complex columns and tables need specialized parsing and quality checks. `PDFPlumberLoader`, `PyMuPDFLoader`, `UnstructuredPDFLoader` and OCR services have different capabilities; verify dependencies, costs, supported formats, and current package status.

### Eager vs lazy loading

My doubt: "load vs processing I don't get".

Loading = read data from its source into a usable representation. Processing = do something with that data, such as count words, split, embed or store it.

```python
# Eager: load collection first, then process
for doc in loader.load():
    print(doc.page_content)

# Lazy: request documents progressively, then process each
for doc in loader.lazy_load():
    print(doc.page_content)
```

`load()` returns a list. `lazy_load()` normally provides an iterator/generator. `next()` pulls the next item; after exhaustion it raises `StopIteration`. JavaScript generator functions (`function*`, `yield`) provide an analogous concept. `list(loader.lazy_load())` materializes the iterator and loses much of the memory advantage. Internal buffering and concurrent loading can change peak memory; lazy loading is not a guarantee of exactly one document in RAM. Batching embeddings and database writes can improve throughput. Distinguish bytes on disk from extracted text and in-memory object size.

### WebBaseLoader and blocked websites

My code requested a Reliance Digital product page and returned `Access Denied`. The HTTP response contained an error page; BeautifulSoup parsed it, and the loader returned the error text as a Document. A request can fail even when the library works. This is distinct from a JS-rendered webpage whose initial HTML lacks its final visible text.

```python
import os
os.environ['USER_AGENT'] = 'GhostPracticeLearningApp/1.0'
from langchain_community.document_loaders import WebBaseLoader
loader = WebBaseLoader('https://react.dev/learn', raise_for_status=True)
docs = loader.load()
```

The user agent identifies requests, not a guarantee of access. `raise_for_status=True` catches HTTP error statuses but not every soft block that returns HTTP 200. Detect invalid content, empty text, redirects, timeouts, missing permissions, duplicate content and extraction failures. Respect site permissions and use official APIs where appropriate. Browser rendering (Playwright/Selenium) can help client-side JavaScript but does not grant permission to blocked sites. `WebBaseLoader` may extract navigation and boilerplate; it is not guaranteed to reproduce precisely the visible article text.

I mistakenly wrote `TextLoader(docs, encoding='utf-8')`. That is incorrect: the input is a list of Document objects, not a path. The correct text is `docs[0].page_content`. JavaScript analogy: after `fs.readFileSync(path, 'utf8')`, do not pass the returned content as a path to another `readFileSync` call.

### Ask questions about a loaded webpage

```python
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
# model is an already configured chat model, e.g. ChatGroq
prompt = PromptTemplate.from_template('''Answer using only the provided context.
If the answer is unsupported, say so.
Context: {context}
Question: {question}''')
chain = prompt | model | StrOutputParser()
context = docs[0].page_content
answer = chain.invoke({'context': context, 'question': 'Explain creating and nesting components.'})
```

This is direct context question answering, not retrieval-augmented generation with a relevance-based retrieval stage. For repeated questions, load once but recognize the whole context is still sent on every call. A prompt to use only the context is not a security boundary and does not guarantee factual grounding. Multiple documents can be combined with `'\n\n'.join(d.page_content for d in docs)`, subject to context limits and provenance. Use low temperature where appropriate, test provider behavior. User's terminal reported deprecation/sunset warnings for `langchain-community` and `langchain-experimental`; treat them as version-dependent integration concerns, not reasons to abandon underlying concepts. Verify current official package migrations before shipping.

## 3. Text splitting — size, overlap and meaning

### CharacterTextSplitter

Default `len()` counts Python string code points, including spaces and newlines (not words or tokens). A fixed character splitter configured with an empty separator can cut mid-word. With other separators, chunk size is not a strict universal maximum. `chunk_overlap` is intended to preserve neighboring context; it does not increase the configured size of each chunk. It can increase number of chunks, total repeated characters, vector storage, embedding cost and retrieval redundancy.

```python
from langchain_text_splitters import CharacterTextSplitter
splitter = CharacterTextSplitter(chunk_size=100, chunk_overlap=20, separator='')
chunks = splitter.split_text('Some text...') # list[str]
chunks_docs = splitter.split_documents(docs) # list[Document], carries metadata
```

`split_documents` processes input Documents independently; if a PDF is loaded per page, a chunk does not automatically cross pages. Preserve source and page identifiers for citations.

Fixed window illustration (no whitespace trimming): size 100, overlap 20, stride 80. Positions 1–100, 81–180, 161–260. In 1,000 characters, overlap 10 creates 11 windows; overlap 90 creates 91 windows. A 10–20% overlap is a starting experiment, not a universal production requirement. Larger chunk sizes do not force larger overlaps.

My paid-leave example: `Employees who have completed six months | of service are eligible for paid leave.` A chunk starting after the boundary may omit the eligibility condition. Repeating the relevant words can preserve it. `six months` is 10 characters, `completed six months` is 20. But if the exact boundary differs, this overlap may still be insufficient.

### RecursiveCharacterTextSplitter

Default separators `['\n\n', '\n', ' ', '']` prefer paragraph breaks, line breaks, spaces, then individual characters. Large pieces are recursively split using lower-priority separators; smaller pieces can be merged while respecting the target size. This preserves text structure heuristically, not semantic understanding.

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter
splitter = RecursiveCharacterTextSplitter(chunk_size=83, chunk_overlap=20)
chunks = splitter.split_text(text)
for i, chunk in enumerate(chunks):
    print(i+1, repr(chunk), len(chunk))
```

Why no visible overlap in my numbered list of Generative AI sentences? If complete line units exceed the requested 20-character overlap, the merging algorithm may drop an entire line rather than retaining its last 20 characters. Overlap can be zero at such a boundary. Try `separators=[' ', '']` for word-based merging or `separators=['']` and `strip_whitespace=False` for a more fixed character-oriented experiment. Do not expect exact overlap for all recursive configurations.

ChunkViz doubt: with size 10 and overlap zero, differently colored `Keval` and `Surat` indicated different chunks. The configured size is a target maximum, not a requirement to fill exactly 10. In the screenshot the site reported 65 total characters, 9 chunks, average 7.2 (65/9). A possible reconstruction of chunk lengths is 10,6,8,9,1,10,6,10,5, where a newline-only chunk would be invisible. That reconstruction was not confirmed against the exact deployed implementation; whitespace handling can differ from Python LangChain. For any implementation, calculate measured total as `sum(len(c) for c in chunks)` and average as `total / len(chunks)` if nonempty. This total may differ from original text length because of trimming or overlap. Inspect `repr` to reveal whitespace.

### SemanticChunker — actual workflow

My experiment used `HuggingFaceEmbeddings` with `sentence-transformers/all-mpnet-base-v2`, CPU, and `SemanticChunker(..., breakpoint_threshold_type='standard_deviation', breakpoint_threshold_amount=1)`. A passage moved from farming to cricket to public safety. I expected three topic chunks; it produced two, with the split after the first farming sentence. The other topics stayed in a single chunk. This is an observed output from my terminal, not a general rule.

In the cited implementation, semantic splitting first separates sentences with a regex. It then builds a combined window for each sentence. Default `buffer_size=1` includes previous and next sentence where present. Example four sentences:

| Index | Embedding input window |
| --- | --- |
| 1 | S1 + S2 |
| 2 | S1 + S2 + S3 |
| 3 | S2 + S3 + S4 |
| 4 | S3 + S4 |

It calls `embed_documents` to create one vector per window, then calculates cosine distance `1 - cosine_similarity` between adjacent vectors. With standard deviation mode, threshold = mean of distances + amount × standard deviation (implementation uses population standard deviation). A breakpoint is detected where distance exceeds threshold. Original sentences are combined between breakpoints, not the overlapping windows themselves. Buffer windows can smooth or shift boundaries; a mathematically selected breakpoint is not a human topic label. Decreasing the amount usually creates more opportunities to split for the same distance distribution; `buffer_size=0` embeds each sentence independently. Neither setting guarantees a desired number of chunks or a maximum chunk size. Single-sentence/empty inputs and unusual punctuation are edge cases to test.

Debugging experiment (private API, version-dependent, not a production contract):

```python
import re
sentences = re.split(text_splitter.sentence_split_regex, text)
distances, _ = text_splitter._calculate_sentence_distances(sentences)
threshold, _ = text_splitter._calculate_breakpoint_threshold(distances)
for i, d in enumerate(distances):
    print(i, d, d > threshold)
```

Compare this to a baseline recursive splitter on the same retrieval test questions. A "smart" chunking strategy is not automatically better. If mixed-topic chunks produce diluted representations, relevant text may rank lower. Semantic chunking incurs embedding computation during splitting, and a normal vector-store ingestion step still needs final chunk embeddings. Sentence windows and final chunk embeddings are different things.

## 4. Retrieval quality — the user should not need to know embeddings

My question: if I can afford 90% overlap, why does retrieval diversity matter? If the top result answers the question, isn't it fine?

For a simple question, yes: one correct, sufficient chunk can be enough. For a multi-part question, it can fail. Example: "When am I eligible for paid leave, how many days do I get and can I carry them forward?" A top-3 search may retrieve three near-duplicates about six-month eligibility, excluding the 18-day allowance and ten-day carry-forward limit. Similarity scores are relative to each query, not permanently assigned to documents, and are not a probability of correctness or completeness. The retrieval layer generally ranks vectors, then returns text; the generator usually receives text, not the vectors.

Another question: what if the user asks only a few words or asks vaguely? Short queries can be semantically relevant. A broad or underspecified query may need clarification, rewriting, query expansion or decomposition. Decomposition can break a multi-part request into focused searches, merge results, deduplicate and rerank. Multi-query retrieval generates alternative queries for improved coverage; query decomposition targets subquestions. HyDE generates a hypothetical retrieval document; it is not evidence. Hybrid search combines lexical (e.g. BM25) and dense signals; combine rankings with methods such as RRF or calibrated scores. MMR balances query relevance and redundancy. Rerankers score candidate pairs more precisely, but cannot find a missing candidate without additional retrieval. Larger `k` can improve coverage but may introduce noise, redundancy and context-budget issues.

A concrete HR assistant example:

- Policy questions: authorized document search.
- Remaining balance: an authorized structured SQL query is often sufficient.
- Eligibility plus personal remaining balance: combine relevant policy and authorized personal data, applying business rules correctly. Do not assume `18 - 7` is always the legal balance (accrual, carryover and pending requests may matter).
- Never let model-generated SQL bypass identity/tenant ownership checks. Use scoped, parameterized queries and validated tool inputs.
- If no evidence supports an answer, abstain, ask a clarification or escalate; don't present a fabricated number.

Privacy discussion: RAG keeps changeable knowledge outside model weights, but does not automatically make information private. Hosted embedding APIs receive chunks; hosted generation APIs receive supplied context. Even a local vector database with a local LLM is not fully local if embeddings go to an external API. Authorization before retrieval, tenant isolation, access controls, encryption, retention and sanitized logs remain necessary. A local model can still leak via misconfigured tools or logging. Distinguish provider processing, retention and training policies; verify contractual terms. Do not send confidential records externally merely because an employee is allowed to see them.

## 5. Vector store motivation — movie recommendations

My tutorial used `My Name Is Khan` vs `Kabhi Alvida Naa Kehna` (shared actors/director, different themes) and `Taare Zameen Par` vs `A Beautiful Mind` (shared broad themes of talent and personal struggles, different language and industry). Dyslexia and schizophrenia are different conditions; don't equate them. The first film was released in 2010, the second in 2006; the learning point is not release-date matching. Keyword metadata alone can miss thematic similarities; dense embeddings can find them. But similarity is not the same as a good recommendation. A fan of an actor might actually want both films.

I challenged the tutorial: what if a user has never watched Hollywood films, even dubbed? Look at watch history, preferred language and interests. This is valid personalization thinking; however, absence of watch history is not an explicit dislike. The platform may simply never have exposed the user to that content. Distinguish inferred preference, explicit preference and missing evidence.

Typical architecture: candidate generation -> scoring -> reranking. Vector search retrieves plausible movie candidates; the ranking stage uses preferences, history, language, availability, freshness, and other signals. Metadata filters can enforce constraints such as available audio language. Content-based filtering uses item features; collaborative filtering learns user-item behavior patterns; hybrid recommendations combine signals. A vector store is a component, not the entire recommender, and an LLM is not required for every recommendation.

```javascript
// Toy scoring with already-scaled, hypothetical signals.
const rank = (movies, languageWeight = 0.4) => movies.map(m => ({
  ...m,
  score: (1-languageWeight)*m.similarity + languageWeight*m.languagePreference
})).sort((a,b) => b.score-a.score);
```

Do not present these weights as production defaults. Calibrate or learn weights and evaluate results. User intent can be session-specific. A preference is often soft, while an explicit availability requirement can be a hard filter.

### Cold start, exploration and bias

My solution for a new user: recommend popular movies in their country and ask about genres/languages; combine the two. Prefer consented first-party data over attempting to acquire a user's external social-media profile. Meta says it does not sell personal information in the sense of selling user profiles to advertisers; targeted advertising and data sharing are different. Do not assume access to an individual's external activity. Country-level data is sufficient for region-based suggestions; geography is not a proxy for guaranteed language preference. Allow onboarding to be skipped and updated.

When declared action preferences differ from actual romance viewing, consider both explicit and implicit feedback. A completed watch plus a negative rating does not establish that the whole genre is disliked. It may be a dislike of the specific film. Look at repeated patterns, recency and exposure.

I proposed a mix: 50–60% action that the user likes, 10% popular romance and the rest diverse or newly released movies to discover interests. This illustrates exploitation (known preferences) and exploration (learning new preferences). Avoid reinforcing a feedback loop by showing only what the user already sees. No percentages are universally optimal; use experiments and suitable metrics. Explore multi-armed bandits later, after understanding uncertainty and online evaluation.

Open scenario from our chat: movie A has 1M views and 92% positive ratings, while movie B is newly released with 100 views and 98% positive ratings; semantic similarity is 0.85 vs 0.95. How can new items get exposure without sacrificing quality? Why is a percentage from a small sample less reliable? Future lesson: sample size, uncertainty, Bayesian smoothing (or confidence bounds), freshness and exploration quotas/bandits. Do not equate views with number of ratings.

## 6. Text to numbers — my core embedding questions

### Corpus, token, token ID

Corpus = collection of text; a document/chunk = one piece of it. Tokenization breaks text into units defined by a particular tokenizer (subwords, punctuation, bytes or other units). Each token has an integer ID in that tokenizer's vocabulary. A word may split into multiple tokens, and special tokens can be added. Token IDs are lookup identifiers; ID 100 being close to 101 does not imply the tokens are semantically close. Distinguish characters, words, tokens, chunks, and vectors. Input token limits matter even if embedding dimensions are fixed.

### Vector, embedding and dimensions

My question: humans imagine 1D, 2D, 3D. How can a model create 768D or 1,536D? Who built this?

Mathematical dimension is not a physical direction that must be visualized. A vector in this context is an ordered list of real numbers, and its dimensionality is its number of coordinates. Example `[21, 65, 175]` can represent age, weight and height. Add two more numerical attributes and it becomes five-dimensional. No new physical universe is created.

```javascript
const vector = [0.76, 0.34, 0.32, 0.45];
console.log(vector.length); // 4 dimensions
```

An embedding is a learned numerical representation expressed as a vector. Not every vector is a learned embedding. Model architecture/output configuration determines the coordinate count; input length changes values, not the output size for a fixed configuration. In real learned embeddings, coordinates generally do not have a simple predefined human-readable meaning. Patterns across dimensions encode learned information. A toy movie vector `[action, romance, comedy]` helps explain capacity but is not how a typical dense embedding model labels its dimensions.

More dimensions can offer more representational capacity, but do not guarantee better semantic search. A well-trained 384-dimensional model can beat a poorly trained 1,536-dimensional model on a particular benchmark. Data, objective, architecture, domain and evaluation matter. Model quality and raw dimension count are different. A 4D illustration is not an actual 768D embedding.

### Under the hood: why short and long texts return the same number of coordinates

My exact conceptual question: A = `I love coding`, B = `Keval`. Same 768D model. Why do both return 768 values despite different lengths?

Our concrete model is `sentence-transformers/all-mpnet-base-v2`. Its model configuration uses hidden size 768; its sentence embedding pipeline uses mean pooling and normalization. The model card notes default truncation beyond 384 word pieces. Check installed configuration if overridden.

1. Tokenizer produces IDs and masks. For illustration, assume A has 3 tokens and B has 1, ignoring actual subword splits and special tokens.
2. The learned token embedding table maps each token ID to a 768-value vector. Position information is incorporated by the architecture. Initially A has shape `(3, 768)`, B `(1, 768)`.
3. Transformer encoder layers use attention and feed-forward computations (plus residual connections and normalization) to make contextualized token representations. Shape remains `(T, 768)` at the encoder output. Values change with surrounding text. Example: bank in "river bank" vs "bank account".
4. Mean pooling averages each coordinate across non-padding token vectors. Shape becomes `(768,)` regardless of T. The mask excludes padding. Real input may include special tokens.
5. Normalization, when used, rescales the vector magnitude, not its dimension count. Some wrappers offer additional normalization settings; turning off wrapper normalization does not necessarily remove normalization already built into the model pipeline.
6. Store the final sentence/chunk vector (and associated text/metadata). A query is embedded in a compatible representation space. Compare query vector with stored vectors.

Mean pooling demo, reduced to four dimensions for arithmetic:

| Token | D1 | D2 | D3 | D4 |
| --- | ---: | ---: | ---: | ---: |
| I | .2 | .4 | .6 | .8 |
| love | .4 | .6 | .8 | .4 |
| coding | .6 | .8 | .4 | .6 |
| Average | .4 | .6 | .6 | .6 |

```javascript
const tokenVectors = [[.2,.4,.6,.8], [.4,.6,.8,.4], [.6,.8,.4,.6]];
const pooled = Array.from({ length: tokenVectors[0].length }, (_, d) =>
  tokenVectors.reduce((sum,v) => sum+v[d],0)/tokenVectors.length
);
```

This averages contextualized token vectors; it is not a complete neural network. Due to floating-point arithmetic, JS console values may show tiny precision differences. Actual model values are learned, not assigned by hand. Other models may use CLS pooling, last-token pooling, learned pooling, projection heads, or multi-vector outputs; don't claim all embeddings use mean pooling.

**My attempted answer to the no-pooling question:** "Without pooling we can't distinguish which specific sentence or paragraph has the exact answer; pooling reduces computation, but even if cost is removed we can't figure out which sentence has our answer."

**Correction:** The core issue is shape mismatch for ordinary single-vector similarity: `(3,768)` and `(1,768)` are token matrices of different lengths. Mean pooling produces one comparable vector per text. It also makes ordinary vector indexing/storage economical. Pooling doesn't find the answer sentence or guarantee semantic completeness; it can lose details. Retrieval selects relevant text, and the LLM uses that evidence to answer. Multi-vector late-interaction retrieval is an alternative that defines a different scoring function across token vectors. There is no universal mathematical impossibility of comparing differently sized sets of token vectors, only incompatibility with the usual single-vector comparison without an appropriate aggregation or scoring method.

### What engineers need to do vs model internals

The tokenizer/model performs token-ID mapping, numerical inference and pooling. The AI engineer selects an appropriate model, controls chunk size and token budgets, configures vector indexing and retrieval, evaluates quality, manages versioning and migration, and handles security, latency and cost. Learn enough ML to reason about the abstractions; do not require manually implementing a trained Transformer in every project.

## 7. Similarity, dimensions, vector storage and migration

Cosine similarity = dot product divided by the product of vector norms. For nonzero vectors in the same dimension and compatible space, it ranges from -1 to 1. A score of 0.95 is not 95% factual accuracy. Cosine distance is commonly `1 - cosine_similarity`, but provider score conventions differ. Dot product, Euclidean distance and cosine are different metrics; on unit-normalized vectors, dot product equals cosine and Euclidean ranking is monotonically related. Check normalization, scoring direction and index configuration.

```javascript
function cosine(a,b) {
  if (!a.length || a.length !== b.length) throw new Error('dimension mismatch');
  const dot = a.reduce((s,x,i) => s+x*b[i],0);
  const denom = Math.hypot(...a)*Math.hypot(...b);
  if (!denom) throw new Error('undefined cosine for zero vector');
  return dot/denom;
}
```

A vector database stores numerical representations and associated data/IDs/metadata, and supports similarity search and often indexing, filtering and persistence. A vector store can also be an in-memory library or wrapper rather than a standalone database. A typical record looks like `{id, text, embedding: [ ... ], metadata: {source, page, tenant_id}}`. Some stores infer dimensions and others require a fixed-size schema. Dimension is not a separate pipeline stage.

At float32, raw vector storage = N × D × 4 bytes. For 1 million vectors: 384D ≈ 1.536 GB, 768D ≈ 3.072 GB, 1,536D ≈ 6.144 GB (decimal GB). Excludes indexes, text, metadata, replicas and overhead. Exact comparisons scale roughly with D per pair; total latency also depends on index, hardware, quantization, query filters, batching and candidate counts. Increasing dimensions does not automatically improve accuracy. Evaluate relevant task data and retrieval metrics.

Important migration question from chat: old 768D model vs new 768D model. Same shape does not guarantee compatible geometry. Different models can represent identical meanings with different coordinate patterns. A 384D query cannot be directly compared with a 768D vector by ordinary cosine; even equal dimensions can be semantically incompatible. Store model/revision, preprocessing, normalization and index metric version. Re-embed existing documents with the new model and build a compatible index, test shadow traffic, switch atomically or by tenant, keep rollback. Do not pad/truncate arbitrary embeddings to force compatibility; only use supported dimensionality-reduction methods validated for the model.

### Hands-on lab: inspect real vectors

```python
from langchain_huggingface import HuggingFaceEmbeddings
from sklearn.metrics.pairwise import cosine_similarity
emb = HuggingFaceEmbeddings(model_name='sentence-transformers/all-mpnet-base-v2',
                            model_kwargs={'device':'cpu'})
corpus = ['I love coding', 'JavaScript is a programming language',
          'Cricket is a sport', 'Keval']
vectors = emb.embed_documents(corpus)
q = emb.embed_query('How do I learn programming?')
print(len(vectors), len(vectors[0]), len(q))
for text, score in sorted(zip(corpus, cosine_similarity([q], vectors)[0]),
                          key=lambda pair: pair[1], reverse=True):
    print(text, float(score))
```

This is an experiment to run locally after installing dependencies; initial weights may require downloading. Do not promise exact similarity scores. Validate ranking with multiple queries, including unrelated and ambiguous ones. This is basic semantic search without a vector DB. Later add an index for speed and scale.

---

# PART II — Proposed AI engineering fundamentals curriculum

This section extends our conversation. These are proposed lessons, not evidence that I have already learned them. Teach in dependency order, and permit diagnostic tests to skip genuinely mastered material. Keep a clear distinction between core (required for application engineering), deeper interview knowledge, and optional research material. The scope is broad ML literacy relevant to AI engineers, not a claim to cover every ML research subject. Start the first release with modules A–D and the current RAG track; grow the rest without sacrificing lesson quality. Claude should verify references, implement working exercises and fill obvious prerequisite gaps as it researches.

## A. Mathematical and data foundations

### A1 — From data to arrays, matrices and tensors (core)

Scalars; vectors; matrices; tensors; axis, rank/shape, rows/columns; dtype and precision; Python lists vs NumPy arrays; JS arrays/typed arrays; shape validation; transpose, reshape, broadcasting, batch dimensions. Clarify tensor rank vs vector dimensionality vs matrix rank; `shape=(3,768)` means 3 rows of 768 coordinates, not a vector with 3 dimensions. Teach indexing, slicing, vectorization, and the cost of loops versus optimized libraries. Use a document-embedding matrix with shape `(N,D)` and a token matrix `(T,D)` as examples.

Lab: display `(batch, tokens, hidden_size)` and `(batch, hidden_size)` before and after pooling; implement a row/column shape checker in JS. Show how inconsistent shapes cause errors. Provide optional NumPy lab.

### A2 — Linear algebra for similarity (core)

Vector addition, scalar multiplication, norm/magnitude, dot product, angle, cosine similarity, Euclidean and Manhattan distance. Orthogonality, unit vectors, normalization, matrix multiplication, weighted sums, linear transformations. Teach that cosine compares orientation rather than length; example `[1,2]` and `[2,4]` have cosine 1 but different Euclidean distances. Illustrate a zero-vector error. Contrast distance and similarity conventions and precision trade-offs. Later discuss high-dimensional geometry and approximate search; do not imply simple 2D diagrams exactly preserve 768D distances.

Lab: implement cosine from scratch, then compare to NumPy/sklearn. Interactive 2D arrows with angle and magnitude controls. Display manual dot product, norm and score. Add an example with identical coordinates across incompatible model versions to motivate model identity.

### A3 — Probability and statistics (core)

Mean, median, percentiles, variance, standard deviation, distributions, outliers, correlation vs causation, conditional probability, base rates, Bayes intuition, sampling bias, confidence intervals and small sample uncertainty. Use SemanticChunker distance thresholds (mean + k × SD) and movie ratings as motivating examples. Explain sample vs population SD and why percentiles have different behavior from standard deviation thresholds. Introduce randomness, seeds, reproducibility, and what a benchmark actually measures.

Lab: threshold visualizer where the learner edits adjacent distances and multiplier k; calculate mean, SD, threshold, cut points and resulting chunks. Another lab compares 98% from 50 ratings with 92% from 100,000 ratings; expose sample sizes and smoothing prior. Teach that evaluation percentages need denominators and uncertainty.

### A4 — Calculus and optimization intuition (core intuition, deeper derivation optional)

Functions, slope, derivatives as local rate of change, partial derivatives, gradients, loss functions, gradient descent, learning rate, optimization convergence, local minima/saddle points intuition. Explain chain rule and backpropagation at a conceptual level, then optional small numerical derivation. No need for a large symbolic calculus prerequisite before RAG. Teach how gradient updates modify model parameters during training, unlike a normal inference request.

Lab: fit `y = wx + b` with squared error; slider for learning rate; visualize loss decreasing or diverging. Use a deterministic tiny synthetic dataset and show prediction vs ground truth.

## B. Machine learning foundations (core literacy)

### B1 — What is ML, DL, NLP and GenAI?

Traditional programming versus learned models; AI umbrella; machine learning, deep learning, NLP, generative models; model, feature, label, target, parameter, hyperparameter, training and inference. Explain supervised, unsupervised, self-supervised and reinforcement learning with appropriate examples. Distinguish classification, regression, clustering, retrieval and ranking. Distinguish generative and discriminative objectives, encoder and decoder roles. A framework is not itself an intelligence model.

### B2 — The ML lifecycle and data quality

Data collection, consent/provenance, cleaning, deduplication, missing values, feature engineering, categorical encoding/one-hot encoding, scaling/standardization, normalization, class imbalance. Train/validation/test splits; time-based splits; leakage and duplicate leakage; representativeness and label quality. Model fitting, hyperparameter tuning, held-out evaluation, deployment, feedback, monitoring and drift. Prevent test-set tuning and data leakage. Explain ground truth and annotator disagreement. Offline quality does not guarantee online user value.

### B3 — Classic algorithms, enough to recognize and choose them

Linear regression (predict a number), logistic regression (classification probability), k-nearest neighbors (distance-based predictions), decision trees and random forests, gradient boosting, naive Bayes, SVM intuition, k-means clustering, PCA for dimensionality reduction. Compare assumptions, interpretability, strengths, failures and inference cost. Do not require every derivation. Use one small sklearn dataset per selected lab; show what `.fit` and `.predict` actually do. Teach baselines before deep learning. PCA compresses representations but is not an arbitrary compatibility fix between different embedding models.

### B4 — Training quality and evaluation

Underfitting/overfitting, bias-variance intuition, regularization (L1/L2, dropout), train/validation curves, cross-validation, early stopping, hyperparameter search, error analysis, calibration. Classification metrics: confusion matrix, accuracy, precision, recall, F1, false-positive/false-negative rates, ROC-AUC and PR-AUC intuition. Regression metrics: MAE, MSE, RMSE; choose by user cost. For skewed data, accuracy can mislead. Use a toy dataset where 99% of examples are negatives. Threshold selection and the trade-off between precision and recall. Teach that similarity is not a probability unless calibrated for a task.

### B5 — Neural networks and deep learning

Neuron = weighted sum + bias followed by activation. Layers, hidden size, weights, parameters, activation functions (ReLU, sigmoid, softmax), forward pass, loss, backpropagation, optimizer (SGD/Adam intuition), batch, epoch, learning rate, dropout, normalization, embeddings as trainable tables. Explain logits vs probabilities, and softmax over choices versus independent sigmoids. A network's layer dimensions are architectural choices, not discovered from each input. Compare training (update parameters) and inference (use learned parameters); gradient-free inference; CPU/GPU/accelerators, batching, memory and latency. Optional PyTorch lab fitting a tiny classifier. Explain CNN/RNN/LSTM at overview level for historical and interview context; focus practical depth on Transformers.

## C. NLP and Transformer fundamentals (high priority)

### C1 — Text processing and classical representations

Corpus, documents, sentence segmentation, tokenization, Unicode and multilingual text, whitespace normalization, vocabulary, token IDs, special tokens, padding, masks, truncation, context window. Subword tokenization (BPE/WordPiece/SentencePiece at conceptual level; do not claim all models use one algorithm). Bag-of-words, one-hot, TF-IDF, sparse features, keyword matching, BM25 intuition. Dense versus sparse vectors; Word2Vec/GloVe/FastText historical intuition; why context-dependent token representations improve on fixed word vectors. Lab compare exact keywords, TF-IDF and dense search on synonyms and proper nouns; note dense retrieval can also fail on exact identifiers.

### C2 — Embedding model internals (deep module based directly on our chat)

Learned lookup table `(vocab_size, hidden_size)`; token IDs vs semantic values; positional information; contextualized tokens; tensor shapes; pooling (mean/max/CLS/last-token), attention mask, normalization, projection. Explain fixed output size and variable input length. Contrast token, sentence, document and multi-vector embeddings. Use `I love coding` vs `Keval`, plus "river bank" vs "bank account". Actual model inspection lab should print tokenizer tokens, IDs, input shape, hidden state shape, pooled shape and final embedding shape; use local weights if available. Distinguish hidden size and final output dimension; a projection can change output dimensions. Display actual model outputs only when generated. See Part I for the worked mean-pooling example.

Training intuition: positive pairs (related text), negatives (unrelated or challenging text), contrastive objectives, triplet intuition, hard negatives, fine-tuning, domain adaptation and multilingual alignment. Explain why a frozen trained model can embed new text without retraining. Distinguish sentence similarity objectives from search query-document objectives; some models use distinct query/document instructions or encoders. Explain why using compatible encoders matters.

### C3 — Transformer architecture and attention

Start with a toy sequence and show why each token needs context. Self-attention, queries/keys/values (Q/K/V), dot-product attention, scaling by `sqrt(d_k)`, softmax attention weights, weighted value vectors, multi-head attention, positional encodings/relative positions, residual connections, layer normalization, feed-forward layers, stacked blocks. Provide optional shape tracing and small numeric example. Distinguish Q/K/V internal attention from a vector database user query. Explain encoder-only (e.g. BERT/MPNet family), decoder-only generative LLMs and encoder-decoder architectures; causal masks versus bidirectional attention and padding masks. Attention weights are not automatically faithful explanations of model decisions. Discuss sequence-length compute and modern efficient-attention approaches at overview level; avoid saying every attention implementation has identical cost.

Read optional original paper `Attention Is All You Need`; annotate architecture diagram, connect each part to our simple example. No pressure to derive all the equations on first reading. Include a glossary and paper-reading exercise.

### C4 — Language model mechanics

Autoregressive next-token prediction, logits, softmax, temperature, top-k/top-p sampling, deterministic decoding caveats, EOS/stop sequences, context window, output limits, training data knowledge versus supplied context, hallucinations, prompt design, structured output, tool calls, streaming, tokens/sec, latency and time to first token. Distinguish embedding models (representation) from generative models (token generation). An LLM is not inherently a fact database, a search engine or a secure authorization mechanism.

### C5 — Model adaptation and serving (interview and applied depth)

Pretraining vs instruction tuning, supervised fine-tuning, preference tuning (RLHF/DPO intuition), in-context learning vs parameter updates, RAG vs fine-tuning (complementary goals), LoRA/PEFT intuition, quantization (FP32/FP16/BF16/INT8/INT4), GPU VRAM/RAM, inference batching, caching (including KV cache), model versioning, prompt versioning, local vs API models, provider rate limits, context budgets. Fine-tuning is not the default way to inject frequently changing private facts. Quantization can change quality/latency and depends on hardware. Test rather than promise smaller is faster.

## D. Search, vector stores and recommendation fundamentals (current track)

### D1 — Dense retrieval from scratch

Embedding dimensions, vector records, normalization, exact brute-force nearest neighbors, `k`, similarity scores and distance direction. Run Part I lab before using a vector store. Add metadata filters and inspect actual retrieved text. Discuss recall of approximate search vs relevance recall. Distinguish embedding time, ingestion time, indexing time and query time.

### D2 — Vector storage and indexing

In-memory stores, FAISS as a similarity-search library, dedicated vector stores, SQL extensions (pgvector), vector-search engines. Teach logical concepts independently of one product: collection/index, ID, upsert, delete, persistence, metadata and tenant filters, schema and dimensions, indexing, batch inserts, exact vs approximate nearest neighbor search. HNSW graph intuition, IVF clustering intuition, PQ and scalar quantization overview. Configurations like search effort vs recall and memory; no need for algorithm implementation initially. Inspect latency and quality, not vendor benchmarks alone. Demonstrate deletion/update and model migration.

### D3 — Ranking and hybrid search

Lexical vs dense vs sparse retrieval, filtering, query rewriting, decomposition, multi-query, HyDE, reciprocal rank fusion, MMR, cross-encoder reranking and late interaction (ColBERT-style overview). Clarify candidate generation vs ranking; ranking cannot rescue evidence absent from candidates. Similarity is not answer correctness. Teach threshold calibration and abstention; score distributions vary by model/query/domain. Include a numerical example of top-k redundancy and a question requiring multiple chunks. Compare methods on a fixed test set.

### D4 — Recommendation systems

Content-based and collaborative filtering, user-item interaction matrix, implicit and explicit feedback, candidate generation/scoring/reranking, personalized ranking, cold start (user and item), region/language, popularity bias, feedback loops, diversity, novelty, serendipity, exploration/exploitation, evaluation (precision@k, recall@k, NDCG, CTR, completion rate, satisfaction, long-term goals). Matrix factorization and embeddings conceptually, then optional mini-lab. Explain that clicks may reflect exposure and not preference; optimize user value rather than only engagement. Use our movie discussion and configurable scoring lab. Include uncertainty and Bayesian smoothing with sample sizes; test whether personalization actually beats a popularity baseline.

## E. RAG fundamentals to production engineering

### E1 — Ingestion and retrieval pipeline

Document sources, loaders, OCR/table/layout parsing, cleaning, deduplication, source and page metadata, eager/lazy processing, fixed/recursive/semantic/token-aware/structure-aware chunking, overlap trade-offs, parent-child chunks, document hierarchies, indexing, incremental updates, embedding model choice, retrieval and generation. Build a baseline before adding advanced features. Store provenance and document versions. Teach the complete two paths separately: ingestion (offline/preprocessing) and user question (online). Explain embedding model may truncate long chunks, independent of the LLM context window.

### E2 — Robust question understanding and answer synthesis

Conversational references, follow-up question rewriting, ambiguity, multi-part questions, no-answer handling, query routing, SQL + vector retrieval, citations, context assembly, token budgets, context order and redundancy, conflicting policies and effective dates, guardrails and escalation. Distinguish semantic relevance from completeness, factual correctness and authorization. Show the paid-leave example and direct web QA from Part I. Teach that user does not need to know the retrieval architecture. Model instructions alone cannot guarantee evidence use.

### E3 — Evaluation and testing

Create realistic gold questions with expected supporting document IDs and acceptable answers. Split development/test sets, include ambiguous, negative, multi-hop, temporal, adversarial and multilingual queries. Retrieval metrics: hit rate/Recall@k, Precision@k, MRR, NDCG; define denominators precisely. Generation metrics: factual accuracy, completeness, groundedness/faithfulness, citation validity, abstention quality. Measure latency p50/p95/p99, token usage, failure rate and cost. LLM-as-judge is fallible; validate with human review and fixed regression cases. Trace failures from loader -> chunk -> embedding -> retrieval -> rerank -> prompt -> output. Use controlled ablations before adopting complex architectures.

### E4 — Security, privacy and reliability

Identity, tenant and row/document authorization; pre-retrieval security filters; least privilege, parameterized database queries; prompt injection and untrusted retrieved text; data minimization; secrets, encryption, retention and deletion; secure logging; data residency and provider review; rate limits, retries with jitter, timeouts, concurrency, idempotency, circuit breakers, fallbacks; cache isolation and freshness. Do not build an agent that can read another tenant's data merely because its prompt says not to. Never rely solely on an LLM to enforce access restrictions. Test denied access, cross-tenant retrieval, malicious documents, model errors, stale policy and deleted documents. Include local model vs external API trust boundary diagram.

### E5 — Deployment, monitoring and migration

FastAPI services, asynchronous I/O and worker queues; batch ingestion; background jobs as an application feature; scheduled updates, versioned indexing, blue-green/alias migration, rollback, observability/tracing, alerts, incident analysis, eval CI, caching, scaling and load testing. Separate model-provider failures from DB failures. Use environment variables/secret management without exposing secrets in UI. Track dependency versions, deprecated integrations and reproducible lock files. Evaluate the simplest working solution first; avoid unnecessary agent graphs.

## F. Frameworks and agentic systems (after conceptual prerequisites)

LangChain Runnable/LCEL, prompts/messages, structured output, tool bindings, retrievers, history-aware pipelines, LangGraph state/nodes/edges, conditional routing, cycles with budgets, checkpoints, human-in-the-loop, workflow vs agent distinctions, tool schemas and validation, retry/fallback, parallel execution and state merge. Agentic RAG, self-correcting flows with termination criteria, safe tool permission boundaries, tool result validation, evaluation of decisions. Introduce MCP as a tool/data integration protocol at a conceptual level when useful; verify current APIs. Distinguish orchestration from the ML model. No framework is necessary to implement every basic operation. Make students explain architecture without naming libraries, then implement using libraries.

## G. Capstone projects (increasing difficulty)

1. **Semantic search from scratch:** 20 small documents, cosine ranking, query input, no LLM; add keyword baseline and evaluation. Explain each shape.
2. **Movie recommendation simulator:** metadata, dense descriptions, watch history, cold-start onboarding, language weights, popularity, feedback, exploration; compare rankings for different personas. No external personal data needed. Use synthetic data and make it explicit.
3. **Document QA baseline:** load authorized local docs, chunk, embed, store, retrieve, answer with source/page; use no-answer tests. Compare direct context vs retrieval.
4. **Enterprise knowledge and HR assistant:** React/Next.js UI, FastAPI, authenticated SQL tools, authorized vector retrieval, policy effective dates, multiple query intents, tenant isolation, prompt injection tests, evaluation and observability. Use fictional employees and policies, not real salary data. Add LangGraph only when workflow requirements justify it. Produce an architecture decision record, test report and incident runbook.
5. **Optional production migration challenge:** change embedding model and rebuild an index without downtime; compare retrieval quality, add rollback and data deletion verification. Document performance/storage trade-offs and compatibility assumptions.

## H. Interview bank and teach-back checkpoints

For each question, require learner response first, then reveal a rubric with expected reasoning and common misconceptions. Do not reduce every question to multiple choice. Mix conceptual, debugging, calculation, coding and architecture problems. Questions should reappear in spaced revision with different examples.

| Question | Expected reasoning / answer-key outline (hide until attempt) |
| --- | --- |
| Is a token always a word? | No; tokenizer-defined unit, IDs are not semantic measurements. |
| Why do `I love coding` and `Keval` return 768 coordinates? | Fixed hidden/output width, contextual token vectors, aggregation/pooling; not one coordinate per word. |
| What if pooling is removed? | Variable token matrices; single-vector comparison not directly defined; multi-vector scoring possible. |
| What changes when embedding dimension grows? | Raw storage and per-pair work grow, quality is empirical. |
| Can two unrelated 768D models share the same index? | Shape compatibility not semantic compatibility; re-embed/validate compatible encoders. |
| Compare `[1,2]` and `[2,4]` using cosine and Euclidean. | Cosine 1; Euclidean sqrt(5); magnitude vs direction. |
| Why can a 384D model beat 1,536D? | Quality, objective, data, domain, architecture, not raw dimensions. |
| Is similarity 0.98 a 98% probability that answer is correct? | No; similarity isn't probability or completeness. |
| Why no overlap in recursive line splitting? | Whole splitting units may be dropped; overlap target not exact. |
| Why does semantic chunking return two chunks for three topics? | Adjacent buffered embeddings and threshold, not human topic count. Inspect real distances. |
| Why not overlap 90% if budget unlimited? | Near-duplicate candidates crowd out other evidence; context noise. |
| User asks three unrelated policy questions. | Decompose/route, retrieve separately, dedup/rerank, synthesize with sources. |
| User asks a two-word vague query. | Semantic search can work; clarify intent when important; rewrite cautiously. |
| What if document contains no answer? | Abstain, clarify or route; don't hallucinate. |
| What if policies conflict? | Provenance, effective dates, authoritative source, uncertainty. |
| What if embedding API is external but LLM local? | Chunks leave infrastructure during embedding; privacy not fully local. |
| How does lazy loading save RAM? | Progressive consumption; materializing all loses benefit; internal buffering matters. |
| Why no TextLoader after WebBaseLoader? | Both return Document lists; use page_content, path not list. |
| Web loader returns Access Denied but `load()` succeeds. | Error HTML parsed; check status and content; authorized access only. |
| Why movie similarity isn't user preference? | Candidate relevance vs personalized ranking, behavior and context. |
| New user has no history. | Consent/preferences, regional/popularity baseline, learn over time; avoid treating absence as dislike. |
| User watches romance but says action. | Combine explicit and implicit signals, exposure and recency; one rating isn't a genre verdict. |
| New movie has 98% positive from a tiny sample. | Uncertainty; ratings count not views; exploration and smoothing. |
| Why train/validation/test splits? | Fit, tune, unbiased final evaluation; prevent leakage. |
| Why can 99% accuracy be bad? | Imbalance, minority-class recall, cost-sensitive metrics. |
| What happens when learning rate is too high? | Overshoot/diverge; inspect loss curve. |
| What's the difference between training and inference? | Parameter updates vs applying learned parameters. |
| What are attention Q/K/V and how do they differ from retrieval? | Internal learned projections and weighted context; not a vector-store query. |
| RAG vs fine-tuning for updated policy documents? | RAG handles changing evidence; fine-tuning adapts behavior; complementary. |
| What causes hallucinations even with RAG? | Retrieval failure, incomplete/conflicting context, model generation errors; measure both stages. |
| How to test an embedding-model replacement? | Versioned reindex, held-out retrieval and answer eval, latency/security, rollback. |
| How to diagnose a production complaint? | Trace source -> extraction -> chunk -> retrieval -> prompt -> generation; reproduce and regress. |

## Suggested pacing

Do not impose a rigid calendar without checking existing GhostPractice learning plan. Suggested progression: first data and math basics + embeddings; then text search/vector stores and RAG; then Transformer and ML model literacy in parallel; finally evaluation/security/production capstone. Use daily small concept lessons and a weekly recall test. Keep core coverage mandatory and label optional math/papers separately. Do not hide fundamental concepts behind prerequisites unnecessarily; allow revisit paths.

---

# PART III — Claude Code implementation instructions

## 1. Integrate into the existing application

Inspect the actual GhostPractice codebase, routing, component conventions, design system, data/content storage, existing progress persistence, accessibility and current exercises before modifying anything. Website reference: `https://ghostpractice.keval-games.workers.dev/`. The chat did not provide repo files or permissions; do not assume the exact framework or folder layout. Build into the existing website instead of starting an unrelated app. Keep current HTML/CSS/JS/React/Python learning content intact. Create a separate first-class track named **AI Engineering & ML Fundamentals** and connect existing GenAI/LangChain lessons to the relevant prerequisites. Avoid duplicate content: reuse or link existing lessons where appropriate. Follow existing repository instructions and established agent workflow, no paid API calls or purchases without owner approval. Prefer deterministic offline simulations and optional local Python experiments for learning.

Before implementing, audit what the site already covers and make a coverage map: existing, needs improvement, new core, advanced, optional. Then implement a complete vertical slice (embeddings + dimensions + pooling + cosine + vector search) with working lessons/exercises/tests and navigation; use the same schema for the rest. If the owner requests full end-to-end build, carry on through prioritized modules with validation. Don't mark a skeletal heading as a complete lesson. If an external dependency or actual model is not available, label the simulation as illustrative and offer runnable local code; don't claim a fabricated measured result.

## 2. Required lesson structure

Each lesson should be self-contained, but show prerequisites and next lesson. Start with a direct answer and one example (in the learner's style), then progressively disclose deeper details. Suggested content structure:

- Title, short purpose, prerequisites, core/advanced/optional tag, expected outcomes.
- One concrete beginner question; intuitive explanation in plain English or light Hinglish where helpful.
- Actual data flow: input, output, types/shapes, what the library does vs engineer responsibilities.
- Worked example (small real arithmetic or clearly hypothetical vectors); code snippets in Python and JS only where they clarify the concept.
- Interactive demo where useful, with state that changes results, reset, readable labels and explanation. Avoid decorative charts without teaching value.
- Common misconceptions, counterexample, limitations, real production consequences.
- Practice: predict output, fix a bug, explain in own words, design a solution, compare alternatives.
- Answer rubric revealed after attempt; explanations for wrong answers; summary notes suitable for copying into Python comments; references with verified links.
- Related interview questions; spaced review prompt and confidence/mastery tracking.

Keep the default lesson readable. Don't turn simple questions such as "what is dimension" into 12 unrelated subsections. Use optional accordions for technical depth, formulas and paper excerpts. Do not invent fake internal implementation as actual source code; label toy code and show real API/source when verified. Preserve the user's underlying doubts and misconceptions as meaningful lesson prompts, not embarrassing quotes.

## 3. Priority interactive demonstrations

These are functional requirements, not a request for screenshots. All demonstrations must work locally in the browser with keyboard and touch input, and should have textual equivalents.

| Demo | Inputs and outputs |
| --- | --- |
| Tokenization and IDs | Editable text; use a real tokenizer if compatible and bundled, otherwise explicitly a toy tokenization; show tokens, IDs and token count, not pretend exact model output. |
| Tensor shape explorer | Token count T and width D; show `(T,D)` before pooling and `(D,)` after; optional batch dimension. |
| Mean pooling calculator | Editable small token matrix; per-column sums, count, average, final vector; padding mask toggle; validate at least one unmasked token. |
| Cosine similarity explorer | Two arrows, angle and magnitude; show dot product, norms, cosine and Euclidean distance; handle zero vectors. |
| Embedding storage calculator | Vector count, dimensions, float bytes; show decimal GB and optionally GiB, explicitly exclude overhead. |
| Semantic search sandbox | Small fixed corpus with clearly labeled toy embeddings or precomputed real vectors with provenance; query vectors, score ranking, k, filtering, selected chunks. |
| Chunking visualizer | Text, size, overlap and separators; show exact emitted text, `repr`-style whitespace, per-chunk lengths, original vs stored char count, duplicates; use actual splitter semantics or document simplified algorithm. |
| Semantic threshold lab | Sentence windows, buffer size, editable/sample distances, threshold type/multiplier, cut points; distinguish simulated distances from real measured ones. |
| Retrieval redundancy / coverage | Query with three subparts, near-duplicate candidates, k, dedup/MMR or simulated diverse retrieval; display evidence coverage. |
| Recommendation ranking | User genre/language/history, candidate scores, editable weights, ranked results, exploration slots; explicit vs implicit signals and small-sample rating example. |
| ML training lab | Tiny linear regression with learning rate, gradient steps, loss chart; training vs inference controls. |
| Classification metric lab | Editable confusion matrix; accuracy, precision, recall, F1 and undefined cases. |
| Attention lab | Small Q/K/V example, softmax weights, weighted value output; shape annotation, mask toggle; toy values labeled. |
| RAG troubleshooting lab | A failure at ingestion/retrieval/authorization/generation; inspect traces and fix one component at a time. |

## 4. Learning and assessment experience

Implement concept notes, code prediction, open-ended teach-back, debugging challenges, small coding tasks and architecture scenarios. Provide clear evaluation rubrics for open-ended answers instead of pretend semantic grading if no model is available. Let learner self-check or compare to model answer. If an optional AI tutor is provided, clearly separate automated feedback from deterministic unit tests and never require paid services. Do not make claims that a learner has mastered a concept simply because they opened a page. Track attempted, revising and mastered (mastery evidence such as exercise/quiz results and self-assessment). Add weekly cumulative review and recall mode with answers hidden until attempt; allow retakes and show improvement. Use existing app persistence where possible and avoid collecting unnecessary personal data.

Assessment levels: L1 recall terms; L2 trace input/output and calculate; L3 explain failure and fix; L4 design a system and justify trade-offs; L5 review an AI-generated architecture and produce regression tests. Aim for L3/L4 in core topics and L2/L3 in optional ML history/math topics. Include incomplete/ambiguous questions like those users ask in real life. Grade reasoning, not exact phrasing or memorized syntax. Include a model answer and a common-wrong-answer explanation for each exercise.

## 5. Engineering acceptance criteria

- All new routes work on mobile and desktop; usable typography, high-contrast colors, no horizontal overflow, accessible form labels and keyboard controls.
- Existing lessons, progress and navigation remain functional. New content fits existing architecture and styling.
- Each core lesson has a real explanation, worked example, exercise, answer rubric, notes and a verified reference; no empty placeholders or broken links.
- Each interactive demo has deterministic testable math; handle empty arrays, zero vectors, size/overlap validation, invalid dimensions, no chunks and rounding. Test with small known inputs. Show assumptions and units.
- Python examples list dependencies and model download requirements; examples not run are labeled as such. Pin/test versions when appropriate. Do not silently use a deprecated integration in new production code without verifying replacement guidance.
- Clearly distinguish actual values, fictional dataset values and simulations. No false claims of benchmark performance or source-code execution.
- Content is grounded in references; don't copy lengthy third-party course transcripts. Verify package names, model cards and current syntax. Cite source links in lessons.
- Security tests for any capstone that accesses data: auth, tenant isolation, prompt injection, stale/deleted records, provider errors. Never embed or upload real private records in demos.
- Run available lint/typecheck/tests/build, review diffs, test navigation and primary interactive flows; report actual results and unresolved blockers. Do not change unrelated architecture without a reason. Deliver a concise changelog, lesson coverage map, and next-priority gaps.

## 6. Copy-ready prompt for Claude Code

> Read this entire handoff before modifying GhostPractice. It contains the learner's actual conceptual journey, corrected answers and a proposed ML/AI engineering curriculum. I want a new first-class AI Engineering & ML Fundamentals learning track integrated into the existing site, not just a set of text articles or a LangChain tutorial. Inspect the repo and existing syllabus, identify duplicates and prerequisites, verify technical details against official references, and design a consistent lesson schema. Preserve my preference for short beginner-first explanations followed by actual data flow, worked examples, JS/Python comparisons, deeper under-the-hood material, production trade-offs, interview questions and open-ended teach-back exercises. Include subjects I have not asked about yet whenever they are necessary prerequisites or useful ML fundamentals. Clearly distinguish essential engineering knowledge from deeper optional ML research mathematics. Start with embeddings, dimensions, tokenization, Transformer output shapes, mean pooling, similarity and vector stores; connect those to our prior text-splitting, RAG and recommendation examples. Implement the interactive demos from the brief, with accessible working controls, actual calculations, hidden answer rubrics and progress tracking consistent with GhostPractice. Use no paid APIs or purchased credits. Prefer deterministic browser simulations and optional local runnable experiments. Do not fake measured model outputs or claim untested code works. Extend through the other modules in dependency order, retaining current content. Use the acceptance criteria; run and report relevant tests, build and review. If you need to make material changes outside the learning module, explain why and preserve the existing site. I want to become an engineer who can independently understand, review, debug and design AI systems, not merely someone who can invoke libraries.

---

# PART IV — Reference and verification guide

The following references are starting points for authoring lessons. The conversation's particular hypothetical numeric examples are not measured results. The MPNet model card, pooling config, SemanticChunker implementation, recursive splitter documentation and Google recommender material were checked when preparing this handoff. Other links are suggested foundational resources; Claude should check current accessibility, edition, course coverage and code APIs before using them in a lesson.

## Verified implementation / reference starting points

- MPNet sentence embedding model card and example pipeline: https://huggingface.co/sentence-transformers/all-mpnet-base-v2
- Model hidden size configuration: https://huggingface.co/sentence-transformers/all-mpnet-base-v2/blob/main/config.json
- Mean pooling configuration: https://huggingface.co/sentence-transformers/all-mpnet-base-v2/blob/main/1_Pooling/config.json
- SemanticChunker source: https://github.com/langchain-ai/langchain-experimental/blob/main/libs/experimental/langchain_experimental/text_splitter.py
- Recursive splitter docs source: https://github.com/langchain-ai/docs/blob/main/src/oss/integrations/splitters/recursive_text_splitter.mdx
- Google recommendation systems course: https://developers.google.com/machine-learning/recommendation/
- Google candidate generation: https://developers.google.com/machine-learning/recommendation/overview/candidate-generation
- Google ML glossary: https://developers.google.com/machine-learning/glossary

## Suggested foundational study resources

- Google Machine Learning Crash Course: https://developers.google.com/machine-learning/crash-course — ML fundamentals, metrics, generalization and embeddings.
- 3Blue1Brown Essence of Linear Algebra and Neural Networks: https://www.3blue1brown.com/ — visual math intuition.
- StatQuest: https://www.youtube.com/@statquest — approachable statistics and ML concepts.
- Hugging Face LLM course: https://huggingface.co/learn/llm-course — tokenizers, Transformers and practical NLP.
- Sentence Transformers docs: https://sbert.net/ — embedding, semantic search and reranking concepts.
- Attention Is All You Need (original paper): https://arxiv.org/abs/1706.03762 — optional reading after attention basics.
- The Illustrated Transformer: https://jalammar.github.io/illustrated-transformer/ — conceptual diagrams, check architecture scope.
- scikit-learn user guide: https://scikit-learn.org/stable/user_guide.html — ML methods and metrics.
- NumPy learning resources: https://numpy.org/learn/ — arrays and numerical computation.
- PyTorch tutorials: https://pytorch.org/tutorials/ — neural network and tensor basics.
- Open-source vector search: https://github.com/facebookresearch/faiss and https://github.com/pgvector/pgvector — compare libraries/storage/index design.
- MTEB benchmark: https://huggingface.co/spaces/mteb/leaderboard — model comparisons; domain-specific evaluation remains important.
- RAG From Scratch, Lance Martin: https://github.com/langchain-ai/rag-from-scratch — advanced retrieval notebooks, check legacy APIs.
- LLM Zoomcamp: https://github.com/DataTalksClub/llm-zoomcamp — hands-on RAG and evaluation.
- Production RAG course previously recommended in chat: https://www.youtube.com/watch?v=mHxLXzYjQRE and https://github.com/pdichone/production-course-main-code — verify curriculum/availability before incorporating.
- LangChain/LangGraph official documentation: https://docs.langchain.com/ — verify current package status and APIs.
- ChunkViz experiment from the conversation: https://chunkviz.up.railway.app/ — optional external demo; compare implementation against actual Python splitter rather than treating as identical.
- OWASP GenAI Security Project: https://genai.owasp.org/ — production AI security concerns.

## Final accuracy notes for Claude

Do not repeat these earlier misconceptions: each word equals one token; an embedding dimension is a physical axis; longer text automatically creates more dimensions; more dimensions always means better retrieval; same dimensionality guarantees cross-model compatibility; pooling finds the exact answer; more overlap enlarges configured chunk size; all recursive splits guarantee overlap; semantic chunking guarantees human topic boundaries; similarity equals probability; vector store equals entire recommendation engine; users who have never watched a genre necessarily dislike it; RAG automatically protects privacy. Correct these with small worked examples, rather than making the learner memorize statements in isolation.

End of handoff.
