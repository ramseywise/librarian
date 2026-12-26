---
title: '02 — RAG & Retrieval: multiple choice and worked problems'
summary: Interview-style questions on this module, 25 multiple choice and 3 worked problems with a numeric answer.
questions:
- id: d1
  depth: intro
  topic: rag-pipeline
  prompt: 'The canonical pipeline, with optional stages in parentheses:'
  options:
  - Ingest → embed → chunk → index; query → (rewrite) → retrieve → (rerank) → generate → (verify)
  - Ingest → chunk → embed → index; query → (rewrite) → retrieve → (rerank) → generate → (verify)
  - Chunk → ingest → index → embed; query → (rewrite) → rerank → retrieve → generate → (verify)
  - Ingest → chunk → index → embed; query → (rewrite) → retrieve → (verify) → (rerank) → generate
  answer: Ingest → chunk → embed → index; query → (rewrite) → retrieve → (rerank) → generate → (verify)
  explanation: 'Text has to be chunked before it can be embedded, and embedded before it can be indexed. Each optional
    stage sits where it acts: rewrite before retrieval, rerank after it, verify after generation.'
- id: d2
  depth: core
  topic: chunking
  prompt: 'Chunking priority order:'
  options:
  - Fixed-size windows first, then semantic splitting as a later refinement
  - Headings first, then paragraph/sentence boundaries, to a token budget
  - Semantic chunking first, falling back to fixed windows when it fails
  - Sentence-level always, with sentences merged upward to fill the token budget
  answer: Headings first, then paragraph/sentence boundaries, to a token budget
  explanation: Headings mark where the author changed topic, which is the cheapest reliable boundary. A section
    over the budget is then split at paragraphs and sentences, so no chunk breaks in the middle of a thought.
- id: d3
  depth: deep
  topic: chunking
  prompt: Why is semantic chunking usually not the default chunking strategy?
  options:
  - It only works on documents that have clear headings, which most real long documents lack
  - It costs an embedding per sentence and has not beaten fixed-size chunks on real long documents
  - It gives exactly the same cuts as recursive splitting, so it adds nothing on real documents
  - It needs a separately fine-tuned embedding model for each domain, which is rarely available
  answer: It costs an embedding per sentence and has not beaten fixed-size chunks on real long documents
  explanation: 'Semantic chunking embeds every sentence to find topic shifts. In Qu et al. (2024, stella-1.5B embedder)
    fixed-size chunks retrieved the right document best on the real long-document sets (HotpotQA F1@5 90.59 against
    87.37 for breakpoint chunking). Semantic chunking won clearly only on synthetic documents stitched from unrelated
    short ones, and changing the embedder moved results more.'
- id: d4
  depth: core
  topic: chunking
  prompt: 'Typical chunk token budget and overlap:'
  options:
  - ~256 tokens, ~32 overlap
  - ~512 tokens, ~64 overlap
  - ~1024 tokens, ~128 overlap
  - ~2048 tokens, ~256 overlap
  answer: ~512 tokens, ~64 overlap
  explanation: 'This is the bank''s starting point, not a law: a chunk long enough to hold one complete idea and
    short enough that its embedding is about one thing, with an overlap of about an eighth so a sentence cut at
    a boundary survives whole in one chunk. Tune both on your own corpus.'
- id: d5
  depth: core
  topic: parent-child-chunking
  prompt: 'Parent/child chunking means:'
  options:
  - Index large chunks, generate from extracted sentences
  - Index small chunks, generate from their parent
  - Duplicate each chunk at two granularities in the same index
  - Chunk by document hierarchy only
  answer: Index small chunks, generate from their parent
  explanation: A small chunk has a precise embedding, so it matches the query well. Its parent section gives the
    model enough surrounding text to answer from.
- id: d6
  depth: core
  topic: chunking
  prompt: A `min_tokens` filter at ingest can cause which silent failure?
  options:
  - Oversized chunks are truncated mid-sentence at the embedding limit
  - Short but valid sections (one-line FAQ answers) are dropped
  - Embeddings drift toward the corpus mean as chunks get shorter
  - BM25 scores become incomparable with cosine scores on short chunks
  answer: Short but valid sections (one-line FAQ answers) are dropped
  explanation: 'A minimum length meant to drop stray headers also drops a complete one-line answer, and nothing
    raises an error: the question simply never retrieves it.'
- id: d7
  depth: core
  topic: embeddings
  prompt: 'E5-family embedding models require:'
  options:
  - L2-normalized inputs and unit-length vectors
  - '`"query: "` / `"passage: "` prefixes'
  - Lowercased text with punctuation stripped
  - A fixed 512-token padding on every input
  answer: '`"query: "` / `"passage: "` prefixes'
  explanation: E5 models were trained with those prefixes on each side, so leaving them out at inference quietly
    lowers retrieval quality.
- id: d9
  depth: core
  topic: hybrid-search
  prompt: Vector-only search and BM25-only search fail in which way?
  options:
  - Vector misses paraphrases of the query; BM25 misses exact tokens in it
  - Vector misses exact tokens such as error codes; BM25 misses paraphrases
  - Both miss exact tokens, and only a reranking stage can recover them
  - Vector misses short queries entirely; BM25 misses long queries entirely
  answer: Vector misses exact tokens such as error codes; BM25 misses paraphrases
  explanation: Embeddings capture meaning, so they match paraphrases but blur a rare exact string such as an error
    code. BM25 matches tokens, so it does the opposite. This is the case for hybrid search.
- id: d10
  depth: core
  topic: rank-fusion
  prompt: Reciprocal Rank Fusion uses which constant?
  options:
  - k = 10
  - k = 60
  - k = 100
  - k is tuned per corpus
  answer: k = 60
  explanation: RRF scores a document as the sum of 1/(k + rank) over the result lists. k = 60 comes from the original
    paper (Cormack et al., 2009) and is the usual default; it flattens the gap between top ranks so one list cannot
    dominate.
- id: d11
  depth: deep
  topic: rank-fusion
  prompt: Why RRF instead of a weighted sum of BM25 and cosine scores?
  options:
  - RRF is provably optimal for hit rate on every retrieval benchmark
  - BM25 and cosine scores are on different scales; ranks need no scaling
  - RRF is much faster to compute than a weighted sum of the two scores on large corpora
  - Weighted sums require embeddings that are normalized to unit length
  answer: BM25 and cosine scores are on different scales; ranks need no scaling
  explanation: BM25 scores are unbounded and change with query length, while cosine similarities sit in a narrow
    band. A weighted sum needs a normalisation tuned per corpus; ranks can be compared as they are.
- id: d13
  depth: deep
  topic: agentic-rag
  prompt: 'CRAG vs Self-RAG, in one line:'
  options:
  - CRAG decides inside the LLM during generation; Self-RAG decides in the graph topology before it
  - CRAG decides in the graph before generation; Self-RAG decides inside the LLM during it
  - Both decide before generation, and CRAG adds a retry step on top
  - Both decide during generation, and Self-RAG adds a separate grader
  answer: CRAG decides in the graph before generation; Self-RAG decides inside the LLM during it
  explanation: CRAG grades the retrieved documents in a separate step and routes on the grade before generating,
    which is control flow you write. Self-RAG trains the model to make those decisions itself while it generates.
- id: d14
  depth: deep
  topic: agentic-rag
  prompt: 'Self-RAG''s canonical mechanism (Asai et al.):'
  options:
  - LLM-driven query expansion into several paraphrases, merged by rank fusion before search
  - Reflection tokens (`[Retrieve]`, `[IsRel]`, `[IsSup]`) emitted mid-generation
  - A confidence gate on retrieved chunks, with a fallback web search if they score low
  - Entity-graph traversal run alongside the vector search, with the results merged
  answer: Reflection tokens (`[Retrieve]`, `[IsRel]`, `[IsSup]`) emitted mid-generation
  explanation: The model is fine-tuned to emit special tokens that say whether to retrieve, whether a passage is
    relevant and whether the output is supported. The other options describe multi-query expansion, a CRAG-style
    gate and GraphRAG.
- id: d16
  depth: intro
  topic: hyde
  prompt: 'HyDE works by:'
  options:
  - Embedding the question and expanding it with synonyms
  - Generating a hypothetical answer and embedding *that*
  - Retrieving twice, once per query variant, and fusing the ranks
  - Reranking with a cross-encoder on hypothetical query pairs
  answer: Generating a hypothetical answer and embedding *that*
  explanation: A question and its answer are worded differently. A made-up answer, even with the facts wrong, is
    written like the documents, so its embedding lands nearer to them than the question's does.
- id: d17
  depth: core
  topic: hyde
  prompt: What does HyDE add to the cost of a retrieval pipeline?
  options:
  - 'Nothing: it reuses the main generation call afterwards'
  - At least one extra generation call before the search
  - One extra embedding call and nothing else
  - A second full pass over the whole index
  answer: At least one extra generation call before the search
  explanation: The hypothetical answer is a short generation, usually by a small model, before the search; one call
    at the least, more if several samples are averaged. It cannot reuse the main call, which runs after retrieval.
    How much latency that adds depends on the model and the stack; measure it on your own.
- id: d18
  depth: deep
  topic: multi-query
  prompt: Multi-query retrieval (RAG-Fusion) searches with several rewrites of the question. Why do the gains shrink
    as more rewrites are added?
  options:
  - The embedding model gets less accurate with each added query
  - Rank fusion can only merge up to three result lists at a time
  - Later rewrites mostly retrieve what earlier ones already found
  - Each rewrite has to be longer than the one before it
  answer: Later rewrites mostly retrieve what earlier ones already found
  explanation: Each rewrite reaches documents the original wording missed, but later variants overlap with earlier
    ones while each still costs a retrieval. Where the gain stops paying depends on the corpus; measure it on your
    own.
- id: d19
  depth: deep
  topic: graphrag
  prompt: 'Why show restraint with GraphRAG?'
  options:
  - GraphRAG is always preferable for large enterprise document corpora
  - It is overkill for factual lookup; a wiki's links already give a graph
  - It should replace vector search as soon as entity extraction is available
  - It only works with proprietary graph databases and their query languages
  answer: It is overkill for factual lookup; a wiki's links already give a graph
  explanation: Building an entity graph costs model calls over the whole corpus and pays off for questions that
    connect many documents. A single fact is answered by one chunk, and a wiki's links are already a graph.
- id: d20
  depth: core
  topic: retrieval-debugging
  prompt: Debugging poor retrieval, what do you measure *first*?
  options:
  - Whether the LLM prompt includes the retrieved context
  - recall@k on a golden set
  - Cross-encoder reranker latency
  - Chunk overlap settings
  answer: recall@k on a golden set
  explanation: The order matters — golden-set recall@k, then embedding/corpus language match, prefix rules,
    chunk truncation, *then* hybrid + reranker, all before touching the LLM.
- id: d21
  depth: intro
  topic: rag-evaluation
  prompt: 'RAGAS''s four standard metrics:'
  options:
  - answer_precision, answer_recall, answer_f1, answer_accuracy, answer_bleu
  - faithfulness, answer_relevancy, context_precision, context_recall
  - groundedness, hallucination_rate, mrr, ndcg, latency_p95
  - hit_rate, coverage, calibration, naturalness, fluency_score
  answer: faithfulness, answer_relevancy, context_precision, context_recall
  explanation: Faithfulness asks whether the answer is supported by the context, and answer relevancy whether it
    addresses the question. Context precision asks whether the relevant chunks rank high, and context recall whether
    the context holds what was needed. Two score the generator and two the retriever.
- id: d22
  depth: core
  topic: rag-applicability
  prompt: Which of these is a reason to change the index, not a reason to skip RAG?
  options:
  - Stable, narrow knowledge that fits in the context window
  - A latency-critical path
  - A poor-quality corpus
  - A corpus of more than a million documents
  answer: A corpus of more than a million documents
  explanation: Scale is a reason to change the index (ANN/HNSW), not to abandon RAG.
- id: r1
  depth: intro
  topic: inverted-index
  prompt: What does an inverted index map?
  options:
  - Each document to the list of terms it contains
  - Each term to the documents containing it
  - Each query to the cached results it returned
  - Each document to its embedding vector
  answer: Each term to the documents containing it
  explanation: A query looks up the posting list of each of its terms, so the search touches only documents that
    share a term with it.
- id: r2
  depth: core
  topic: bm25
  prompt: In BM25, what does the parameter b control?
  options:
  - How quickly repeated occurrences of a term stop adding score
  - The weight of rare terms
  - The number of results returned
  - How strongly the score is normalised for document length
  answer: How strongly the score is normalised for document length
  explanation: b = 0 ignores length and b = 1 normalises fully. Term-frequency saturation is the job of k1.
- id: r3
  depth: intro
  topic: embedding-search
  prompt: When does embedding search beat keyword search?
  options:
  - The same meaning is expressed in different words
  - The query is an exact product code or part number
  - The corpus is small enough to scan
  - The query contains a rare proper name
  answer: The same meaning is expressed in different words
  explanation: Embeddings match on meaning. Keyword search wins on exact identifiers and rare names, which is why
    hybrid search runs both.
- id: r4
  depth: core
  topic: rank-fusion
  prompt: What does reciprocal rank fusion need from each result list?
  options:
  - Scores on a common scale
  - A trained weight for each retriever
  - Only each document's rank
  - Relevance labels
  answer: Only each document's rank
  explanation: RRF sums 1/(k + rank) across lists. Ignoring the scores is what makes it robust when BM25 and cosine
    scores are on different scales.
- id: w33
  depth: core
  topic: tf-idf
  prompt: A term appears 3 times in a document and in 10 of the 1,000 documents in the corpus. With TF-IDF = count
    × log10(N / df), what is its score in that document?
  answer: '6'
  explanation: IDF = log10(1000 / 10) = 2, so TF-IDF = 3 × 2 = 6. A term in every document would score 0.
  lesson: generative-ai/02-rag-retrieval/notes/03-keyword-semantic-and-hybrid-search
- id: w34
  depth: core
  topic: rank-fusion
  prompt: A document is ranked 1st by keyword search and 4th by vector search. What is its reciprocal rank fusion
    score with k = 60, to 3 decimal places?
  answer: '0.032'
  explanation: 'RRF sums 1 / (k + rank) over the lists: 1/61 + 1/64 = 0.01639 + 0.01563 = 0.0320. Only ranks enter,
    so the two score scales never need reconciling.'
  lesson: generative-ai/02-rag-retrieval/notes/01-rag-pipeline
- id: w35
  depth: core
  topic: cosine-similarity
  prompt: What is the cosine similarity of the vectors (1, 2, 2) and (2, 0, 1), to 3 decimal places?
  answer: '0.596'
  explanation: 'Dot product: 2 + 0 + 2 = 4. Lengths: √9 = 3 and √5 = 2.236. Cosine = 4 / (3 × 2.236) = 0.5963.'
  lesson: generative-ai/02-rag-retrieval/notes/03-keyword-semantic-and-hybrid-search
- id: x7
  depth: deep
  topic: reranking
  prompt: A cross-encoder judges query–document relevance better than a bi-encoder. Why is it still used only to rerank
    the top 20–50 candidates and not to search the whole corpus?
  options:
  - Its scores cannot be compared across documents, so it cannot rank a whole corpus
  - It stores one vector per token, so the index grows too large to hold in memory
  - It reads query and document together, so nothing is precomputed
  - It can only score documents that are shorter than the query itself, which excludes most
  answer: It reads query and document together, so nothing is precomputed
  explanation: A bi-encoder embeds documents once, at ingest, and a query is one embedding plus a nearest-neighbour
    search. A cross-encoder has nothing to precompute, so its cost grows with the number of documents scored. Running
    it on a short candidate list keeps most of its quality at a bounded cost. One vector per token is ColBERT's cost,
    not the cross-encoder's.
  lesson: generative-ai/02-rag-retrieval/notes/05b-query-parsing-conversational-retrieval-and-reranking
- id: x8
  depth: deep
  topic: ann-search
  prompt: Raising `ef` at query time makes an HNSW search slower and its recall higher. What is the mechanism?
  options:
  - '`ef` adds layers to the graph, so the search starts from further away and covers more of it'
  - '`ef` is the number of links each node gets when the index is built, so changing it needs a rebuild'
  - '`ef` is how many candidates the search keeps: a wider beam avoids local optima but computes more distances'
  - '`ef` re-embeds the query at a higher numeric precision before searching the graph'
  answer: '`ef` is how many candidates the search keeps: a wider beam avoids local optima but computes more distances'
  explanation: A graph walk misses the true nearest neighbours when it stops at a local optimum. Keeping more
    candidates gives it more ways around one, and each candidate kept costs distance computations. `ef` therefore
    buys recall with latency, and the right value is one you measure on your own vectors.
  lesson: generative-ai/02-rag-retrieval/notes/04-vector-databases-and-ann
---
