# CS 410 Software Usage Tutorial — Narration Script (~4.5 minutes)

Use alongside `slides.html` and a live terminal running `./demo-walkthrough.sh`.

---

### Slide 1 — Title (20s)
"Hi, I'm Dongkyu Kim, NetID `dongkyu3`. For my CS 410 course project, I built **katok**, a local-first command-line search tool for KakaoTalk chat history. In this walkthrough, I'll briefly explain the problem and architecture, show how to build and run katok on a reproducible synthetic dataset, and share the retrieval evaluation results."

### Slide 2 — Problem & Motivation (30s)
"KakaoTalk is the main messenger in South Korea, so years of account numbers, schedules, and technical discussions end up buried in chat rooms. The built-in search only matches exact keywords, which fails when you remember what a conversation was about rather than the exact words used. At the same time, chat history is private, so uploading it to a cloud search API is not an option. katok solves this by keeping an encrypted local archive on disk and running four search modes locally."

### Slide 3 — Architecture & Two-Tier Chunking (40s)
"Here is how the pipeline works. Messages come either from the local KakaoTalk macOS database or from a synthetic JSONL fixture, and `sync` writes them into an encrypted SQLCipher archive. Because chat messages are short, katok builds two granularities: consecutive messages from the same speaker become micro-chunks, and consecutive micro-chunks within a five-minute window are grouped into a parent window. When new messages arrive, katok only rebuilds the tail after the last stable parent-window boundary. Keyword and BM25 search over micro-chunks, while semantic search embeds parent windows locally using EmbeddingGemma-300m."

### Slide 4 — Four Search Modes & Hybrid RRF (35s)
"Each search mode covers a different need. `keyword` handles exact identifiers like bank accounts and error codes. `bm25` uses SQLite FTS5 for ranked lexical matching. `semantic` finds conceptual matches and paraphrases across Korean and English. Finally, `hybrid` reconciles the granularity difference between BM25 micro-chunks and semantic parent windows: it lifts each BM25 chunk hit to its containing parent window and combines both rankings using Reciprocal Rank Fusion with k equals 60. By default, search only prints short snippets, and full text is inspected only on demand with optional redaction."

### Slide 5 & 6 — Live Terminal Walkthrough (1m 45s)
*(Switch to terminal and run `./demo-walkthrough.sh` or step through each command live)*
"Now let's run the tool end-to-end on our synthetic fixture so anyone can reproduce this without KakaoTalk installed.
1. First, we build the release binary with `cargo build --release`.
2. Next, we run `sync --source fixture benchmark/corpus.jsonl --json` into a fresh temporary data directory. That ingests 129 synthetic messages across 40 conversation episodes into an encrypted SQLCipher archive in about 20 milliseconds.
3. Then we run `index --json` to embed all 40 parent windows locally with EmbeddingGemma-300m.
4. Now let's test the four search modes:
   - `search keyword` for the synthetic bank account `3333-00-9182741` returns the exact dinner-settlement chunk in under 10 milliseconds.
   - `search bm25` for `ERR-5042` returns the backend on-call incident chunk.
   - `search semantic` for a Korean paraphrase — asking where to wire the dinner money without sharing exact words — ranks the right parent window first.
   - `search hybrid` for a mixed Korean-English query about ProctorU exam deadlines fuses BM25 and semantic rankings at the parent-window level.
5. Finally, we inspect a chunk with `chunk get --redact` to mask sensitive patterns, and export a date-bounded Markdown transcript with `transcript`."

### Slide 7 — Evaluation Results (45s)
"To verify effectiveness without exposing real chat logs, I created a 40-episode synthetic benchmark with 30 queries split evenly across exact-term, paraphrase, and mixed categories, and ran `benchmark/run_eval.py`.
- `keyword` achieved 1.000 P@1 and MRR on exact terms in under 9 ms, but 0.000 on paraphrases and mixed queries.
- `semantic` and `hybrid` achieved 1.000 MRR on both paraphrase and mixed queries, and 0.973 MRR / 0.980 nDCG@5 overall.
- Interestingly, the benchmark revealed a real Korean tokenization issue: when Korean particles attach directly to ASCII IDs like `PR-418로`, FTS5 `unicode61` indexes them together and misses the token, so BM25 scored 0.600 on exact terms and couldn't boost `PR-418` in RRF. That points directly to adding trigram indexing or substring fallback as the next improvement.
- Lastly, all four search modes passed under macOS `sandbox-exec` with all network access denied, confirming zero outbound network calls."

### Slide 8 — Team Contribution & Closing (20s)
"This was a one-person project, so I handled the archive, chunking, all four search modes, the synthetic evaluation suite, documentation, and this tutorial. All code, documentation, and evaluation scripts are in the repository linked on TextData and can be reproduced with `cargo test` and `python3 benchmark/run_eval.py`. Thanks for watching."
