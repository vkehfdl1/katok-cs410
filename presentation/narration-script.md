# CS 410 Software Usage Tutorial — Narration Script (~4 minutes, 7 Slides)

Use alongside `slides.html` and a live terminal running `./demo-walkthrough.sh`.

---

### Slide 1 — Cover (15s)
"Hi, I'm Dongkyu Kim, NetID `dongkyu3`. For my CS 410 course project, I built **katok**, a local-first search CLI for KakaoTalk chat history. In this walkthrough, I'll show the problem, the architecture, a live reproducible CLI demo, and evaluation results on my real 64,912-message archive."

### Slide 2 — Problem (30s)
"On the left is standard KakaoTalk: built-in search only matches exact substrings, so searching a paraphrase like '회식비 입금할 계좌' returns zero results even when the bank account is right there across three short turns. On the right is katok running locally on an encrypted SQLCipher archive—finding the multi-turn conversation via hybrid search and exact codes in under 10 milliseconds, with zero cloud uploads."

### Slide 3 — Architecture (35s)
"Messages come from either the macOS KakaoTalk database or a synthetic JSONL fixture into an encrypted SQLCipher archive. katok builds two granularities: same-sender micro-chunks for keyword and FTS5 BM25 search, and 5-minute parent windows embedded locally into 768-dim vectors. When new messages arrive, katok only rebuilds the tail past the last stable 5-minute boundary. Hybrid search lifts BM25 micro-chunk hits to their containing parent windows and fuses them with semantic ranks via Reciprocal Rank Fusion with k equals 60."

### Slide 4 — Four Search Modes & Privacy (25s)
"Each mode has a clear role: `keyword` for exact IDs and account numbers, `bm25` for fast FTS5 lexical ranking, `semantic` for local dense retrieval, and `hybrid` for granularity-aligned RRF fusion. By default, search prints short snippets only; full text requires explicit `chunk get --redact`, and all four modes pass under macOS `sandbox-exec` with network access denied."

### Slide 5 — Live CLI Usage Walkthrough (1m 30s)
*(Switch to terminal and run `./demo-walkthrough.sh`)*
"Anyone can reproduce the full pipeline without KakaoTalk installed using the synthetic fixture:
1. Build with `cargo build --release --bin lazykatok`.
2. Ingest `benchmark/corpus.jsonl` with `sync --source fixture` and build the local vector index with `index`.
3. Run `search keyword`, `search bm25`, `search semantic`, and `search hybrid`—notice how keyword and BM25 return micro-chunks while semantic and hybrid return parent windows.
4. Finally, inspect a chunk with `chunk get --redact` and export a Markdown transcript with `transcript`."

### Slide 6 — Real Archive Evaluation (40s)
"Instead of relying only on a small synthetic test, I evaluated all four modes on my real encrypted archive—64,925 messages across 325 chats and 11,969 parent windows—using 60 balanced queries split evenly across exact-token, low-overlap paraphrase (8.4% lexical overlap), and mixed entity-plus-intent categories, reporting aggregate metrics only. Lexical modes (`keyword` and `bm25`) score 0.95 to 0.98 nDCG@10 on exact tokens in under 15 milliseconds, but drop to 0.000 on paraphrases and mixed queries. Local semantic search recovers 60% Hit@10 on paraphrases and 75% on mixed queries, and combining them via parent-window Hybrid RRF reaches 0.627 nDCG@10, 0.584 MRR, and 76.7% Hit@10—nearly double every individual mode."

### Slide 7 — Team Contribution & Reproducibility (15s)
"This was a solo project—I built the archive, chunking, all four search modes, evaluation, documentation, and this tutorial. All code, tests, and the public synthetic benchmark are at `github.com/vkehfdl1/katok-cs410`. Thanks for watching."
