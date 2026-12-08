# katok: Local-First Search and Exploration for KakaoTalk History

**Course:** CS 410 — Text Information Systems (Fall 2026, UIUC)  
**Author / Project Coordinator:** Dongkyu Kim (`dongkyu3`) — 1-person team

---

## 1. Overview

KakaoTalk is the primary messaging platform in South Korea, where personal schedules, account numbers, technical discussions, and shared files accumulate over years. The built-in client search only supports basic keyword matching, which fails when a user remembers the meaning of a conversation rather than its exact wording, or when relevant context is split across short back-and-forth turns.

**katok** is a local-first Rust command-line tool that ingests KakaoTalk history into an encrypted local SQLCipher archive and provides four complementary retrieval modes without sending chat data to any external server:

1. **Keyword (`search keyword`)** — exact substring matching for IDs, account numbers, and error codes.
2. **BM25 (`search bm25`)** — ranked lexical retrieval via SQLite FTS5 (`unicode61`) over conversation micro-chunks.
3. **Semantic (`search semantic`)** — dense vector retrieval using a locally executed multilingual embedding model (`embeddinggemma-300m-q4`, 768 dimensions) over conversation parent windows.
4. **Hybrid (`search hybrid`)** — Reciprocal Rank Fusion (`k = 60`) combining BM25 lexical rankings lifted to parent-window granularity with semantic parent-window rankings.

Because real chat logs are private and cannot be shared, the repository includes a **synthetic fixture pipeline and a reproducible IR evaluation suite** so graders and users can run every feature and reproduce all reported metrics without a local KakaoTalk installation.

---

## 2. How to Use the Software (Usage Guide)

### 2.1 Prerequisites

- **Rust toolchain** (1.91+ recommended; tested with `rustc 1.100.0`)
- **Python 3.10+** (standard library only, for running the evaluation script)
- **macOS (Apple Silicon)** for live KakaoTalk database ingestion. For grading and evaluation on synthetic fixtures, no KakaoTalk installation or special macOS permissions are required.

### 2.2 Build from Source

```bash
cargo build --release --bin lazykatok
```

The compiled binary is placed at `target/release/lazykatok` (or `$CARGO_TARGET_DIR/release/lazykatok` if `CARGO_TARGET_DIR` is set).

### 2.3 Quick Start with Synthetic Fixtures (Reproducible Grader Demo)

To test all retrieval, privacy, and export features without touching any real KakaoTalk account:

```bash
BIN=./target/release/lazykatok
DATA_DIR=$(mktemp -d)

# 1. Ingest synthetic JSONL chat history into an encrypted SQLCipher archive
"$BIN" --data-dir "$DATA_DIR" sync --source fixture benchmark/corpus.jsonl --json

# 2. Build the local semantic embedding index (embeddinggemma-300m-q4, 768-dim)
#    For a fast offline smoke test without downloading the ONNX model, set KATOK_EMBEDDER=local-test
"$BIN" --data-dir "$DATA_DIR" index --json

# 3. Run all four search modes (returns snippet-only hits by default)
"$BIN" --data-dir "$DATA_DIR" search keyword "3333-00-9182741" --limit 5 --json
"$BIN" --data-dir "$DATA_DIR" search bm25 "ERR-5042" --limit 5 --json
"$BIN" --data-dir "$DATA_DIR" search semantic "회식비 입금할 은행 계좌 어디로 보내야 해" --limit 5 --json
"$BIN" --data-dir "$DATA_DIR" search hybrid "ProctorU 시험 마감 시간과 준비물" --limit 5 --json

# 4. Inspect full text on demand with privacy redaction
CHUNK_ID=$("$BIN" --data-dir "$DATA_DIR" search keyword "3333-00-9182741" --limit 1 --json \
  | python3 -c "import sys,json; print(json.load(sys.stdin)[0]['chunk_id'])")
"$BIN" --data-dir "$DATA_DIR" chunk get "$CHUNK_ID" --redact --json

# 5. Export a date-bounded Markdown transcript
"$BIN" --data-dir "$DATA_DIR" transcript \
  --chat chat-friends --since 2026-09-01T00:00:00Z --out "$DATA_DIR/transcripts" --json
```

### 2.4 Using Live macOS KakaoTalk Data (Optional)

On macOS with KakaoTalk installed and Full Disk Access granted to the terminal:

```bash
lazykatok doctor          # Verify permissions, archive path, and configuration
lazykatok sync            # Incrementally sync new messages from local KakaoTalk DB
lazykatok index           # Incrementally embed new parent windows
lazykatok search hybrid "query text" --limit 10
```

### 2.5 Swapping Embedding Backends

The default semantic backend runs `fastembed` (`embeddinggemma-300m-q4`, 768-dim) locally. Alternative backends can be selected via environment variables or `katok.toml`:

| Environment Variable | Description |
| --- | --- |
| `KATOK_EMBEDDER` | `local` (default), `local-test` (deterministic offline test embedder), `openai-compatible`, `http`, or `inl` (loopback daemon) |
| `KATOK_EMBED_URL` | Endpoint URL for an OpenAI-compatible embedding server (e.g., Ollama, llama.cpp, vLLM, TEI) |
| `KATOK_EMBED_MODEL` | Model name recorded as `openai/<model>` in vector metadata |
| `KATOK_EMBED_DIM` | Embedding vector dimensionality (e.g., `768`, `1024`) |
| `KATOK_EMBED_API_KEY` | Optional Bearer token for the endpoint |

Vector metadata stores the embedder model identifier, preventing vectors from different models from being mixed and triggering re-indexing when the backend changes.

---

## 3. How the Software Is Implemented

### 3.1 System Architecture

```
  KakaoTalk macOS DB / Synthetic JSONL Fixture
                     │
                     ▼  sync (incremental cursor)
        Encrypted SQLCipher Archive (archive.db)
                     │
                     ▼  two-tier chunking (tail-scoped rebuild)
       ┌─────────────┴─────────────┐
       ▼                           ▼
  Micro-Chunks                Parent Windows
  (same sender, ≤10m/30m)     (same chat, ≤5m, ≤3000 chars)
       │                           │
       ├─► LIKE substring          └─► Local ONNX Embedder
       │   (search keyword)            (embeddinggemma-300m-q4, 768d)
       │                                     │
       └─► SQLite FTS5 BM25                  ▼
           (search bm25)              Vector Index (search semantic)
                   │                         │
                   └──► Lift chunks ──► Parent-Window RRF (k=60)
                        to windows           │
                                             ▼
                                      search hybrid
```

### 3.2 Encrypted Archive & Ingestion (`src/archive/`, `src/adapters.rs`, `src/kakao/`)

- Messages are normalized into a local SQLCipher-encrypted SQLite database (`archive.db`) with stable `(account_hash, chat_id, message_id)` keys and incremental sync cursors.
- Source adapters isolate ingestion from storage: the macOS KakaoTalk reader and the synthetic JSONL fixture adapter (`--source fixture`) feed the exact same archive schema and indexing pipeline.
- Media attachments can be archived via `media get` / `media backfill` before KakaoTalk's 14-day CDN links expire.

### 3.3 Two-Tier Chunking & Tail-Scoped Incremental Rebuild (`src/chunking.rs`, `src/chunking/parent.rs`)

Chat messages are short and fragmented, so indexing individual messages loses conversational context while indexing entire rooms dilutes relevance. katok uses two granularities:

1. **Micro-chunks (`build_chunks`)**: Consecutive text messages by the same sender in the same chat within a time gap threshold (`600s` for group chats, `1800s` for direct chats) are merged into a single micro-chunk. Each chunk receives a content-derived deterministic SHA-256 ID.
2. **Parent windows (`build_parent_windows`)**: Consecutive micro-chunks in the same chat within `DEFAULT_PARENT_WINDOW_SECONDS = 300` seconds (5 minutes) and `DEFAULT_PARENT_WINDOW_MAX_CHARS = 900` characters are grouped into a parent window formatted as `[sender] text` lines (tightened from 3,000 chars to reduce embedding dilution on long multi-topic chats).

When new messages arrive, `rebuild_chunks_for_chats` avoids rebuilding the entire archive: it locates the last stable parent-window time-gap boundary before the earliest modified timestamp in each touched chat and recomputes only the tail. Because chunk boundaries depend only on preceding messages and never cross chat rooms, tail-scoped rebuilding produces identical IDs and rows to a full rebuild.

### 3.4 Retrieval Modes & Hybrid RRF Fusion (`src/search.rs`, `src/semantic/`, `src/hybrid.rs`)

- **Keyword (`search keyword`)**: Case-insensitive substring query over micro-chunks. Fast (~9 ms) and immune to tokenizer splits on hyphens, slashes, or Korean particles attached to alphanumeric codes.
- **BM25 (`search bm25`)**: SQLite FTS5 virtual table using `unicode61` tokenization and BM25 ranking over micro-chunks (~8 ms).
- **Semantic (`search semantic`)**: Encodes parent windows into 768-dim dense vectors using `fastembed` (`embeddinggemma-300m-q4`) and ranks by cosine similarity.
- **Hybrid (`search hybrid`, `src/hybrid.rs`)**:
  - BM25 ranks micro-chunks, whereas semantic search ranks parent windows.
  - Each input retrieves `limit * 3` candidates (`CANDIDATE_MULTIPLIER = 3`).
  - `lift_to_windows` maps each BM25 micro-chunk hit to its containing parent window(s), keeping each window at the rank of its best-scoring child chunk.
  - `reciprocal_rank_fusion` combines the lifted lexical window list and the semantic window list using:
    $$\text{RRF}(w) = \sum_{r \in \{\text{BM25}, \text{Semantic}\}} \frac{1}{k + \text{rank}_r(w)}, \quad k = 60$$
  - Ties preserve first-seen order (favoring the lexical list). If the semantic index is missing or stale, `search hybrid` fails explicitly (`semantic_index_missing`) rather than silently falling back to lexical-only results.

### 3.5 Privacy Safeguards

- **Snippet-first output**: Search commands return short snippets (`config.snippet_length`) rather than full conversation dumps. Full text requires an explicit `chunk get`, `chunk context`, or `chunk parent` call, with optional `--redact` masking.
- **Zero telemetry & offline search**: No analytics or outbound calls are made during search.
- **Automated privacy tests**: All automated tests run exclusively against synthetic fixtures; `scripts/verify_release_config.py` scans commits for privacy leaks.

---

## 4. Evaluation

We evaluated katok on two benchmarks: (1) a **real personal KakaoTalk archive** (64,912 messages, 41,340 micro-chunks, 11,380 parent windows across 325 chats; aggregate metrics only, zero private content published), and (2) a **public synthetic benchmark** (`benchmark/`) so graders can reproduce the full pipeline without a KakaoTalk installation.

### 4.1 Real Personal Archive Benchmark (64,925 Messages, 11,969 Parent Windows)

To measure realistic retrieval behavior at personal-archive scale—with informal Korean, short turns, repeated daily topics, and noise—we evaluated 60 balanced known-item queries across 325 chats (aggregate metrics only; zero private text published):
- **20 `exact-token` queries**: rare remembered identifiers/tokens (mean lexical overlap `1.000`).
- **20 `paraphrase` queries**: natural Korean search questions generated with `qwen/qwen4-max` avoiding exact words from the conversation (verified mean lexical overlap `0.084`).
- **20 `mixed` queries**: natural Korean search questions combining one anchor entity with paraphrased intent (mean lexical overlap `0.581`).

All 11,969 parent windows (900-char cap) were embedded locally via `inl 0.4.3` (`google/embeddinggemma-2`, Metal `bf16` SDPA with canonical `task: search result | query: ` / `title: none | text: ` retrieval prompts).

#### Overall Performance (60 queries, 11,969 real parent windows)

| Mode | P@1 | Hit@5 | Hit@10 | MRR | nDCG@5 | nDCG@10 | Median (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `keyword` | 0.317 | 33.3% | 33.3% | 0.325 | 0.327 | 0.327 | 15.4 | 17.8 |
| `bm25` | 0.317 | 31.7% | 31.7% | 0.317 | 0.317 | 0.317 | 8.8 | 10.8 |
| `semantic` | 0.217 | 36.7% | 48.3% | 0.280 | 0.290 | 0.327 | 230.4 | 245.0 |
| **`hybrid`** | **0.517** | **68.3%** | **76.7%** | **0.584** | **0.601** | **0.627** | 232.0 | 243.3 |

#### Breakdown by Query Category (nDCG@10 / Hit@10)

| Category (20 queries each) | `keyword` | `bm25` | `semantic` | **`hybrid`** |
| --- | ---: | ---: | ---: | ---: |
| `exact-token` | **0.982 / 100%** | 0.950 / 95% | 0.032 / 10% | 0.932 / 95% |
| `paraphrase` (8.4% overlap) | 0.000 / 0% | 0.000 / 0% | **0.377 / 60%** | **0.377 / 60%** |
| `mixed` (entity + intent) | 0.000 / 0% | 0.000 / 0% | **0.573 / 75%** | **0.573 / 75%** |

Key takeaways from the real archive:
- **Hybrid RRF nearly doubles every single mode**: Across 60 balanced queries over 11,969 real windows, `hybrid` reaches **0.627 nDCG@10** and **76.7% Hit@10**, compared to `0.317` (`bm25`), `0.327` (`keyword`), and `0.327` (`semantic`).
- **Clear lexical vs. semantic complementarity**: Lexical modes achieve 0.95–0.98 nDCG@10 on exact tokens in ~9–15 ms but collapse to 0.000 on paraphrases and multi-word mixed queries. Local semantic search recovers 60% Hit@10 on low-overlap paraphrases and 75% Hit@10 on mixed queries, while parent-window RRF preserves both strengths.
- **Retrieval prompts + 900-char windows**: Fixing missing EmbeddingGemma `input_type` prompts in `inl 0.4.3` and tightening `DEFAULT_PARENT_WINDOW_MAX_CHARS` from `3,000` to `900` increased dense positive-negative cosine margin by +32% (`0.1017 → 0.1341`) and boosted dense `natural-clause` MRR by +71% (`0.129 → 0.220`).

### 4.2 Reproducible Synthetic Benchmark (`benchmark/`)

To evaluate retrieval quality without publishing private chat logs, we constructed a synthetic benchmark (`benchmark/corpus.jsonl`, `benchmark/queries.json`, `benchmark/run_eval.py`):

- **Corpus**: 129 synthetic messages organized into 40 conversation episodes (3–4 turns each across 5 fictional rooms: engineering on-call, study group, friends, apartment notices, and side-project chat), covering informal Korean, technical English, and mixed Korean/English phrasing.
- **Queries (30 total)**:
  - **10 `exact-term`** queries (synthetic bank account numbers, error codes, PR numbers, Wi-Fi SSIDs, CIDR blocks, flight codes).
  - **10 `paraphrase`** queries (Korean conceptual questions with no exact lexical overlap).
  - **10 `mixed`** queries (combining an English/technical entity with a paraphrased Korean intent).
- **Metrics**: Precision@1, Precision@3, Precision@5, MRR, nDCG@5, nDCG@10 (evaluated at parent-window/episode level), median and p95 CLI latency, and an OS-level zero-network verification.

Reproduce all measurements with:

```bash
python3 benchmark/run_eval.py --bin /path/to/lazykatok --embedder local
```

### 4.2 Measured Results (Local `embeddinggemma-300m-q4`, Apple M4 Max)

- **Archive sync time**: 20.1 ms | **Semantic index build time (40 parent windows)**: 1,812.3 ms

#### Overall Performance (30 queries)

| Mode | P@1 | P@3 | P@5 | MRR | nDCG@5 | nDCG@10 | Median (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `keyword` | 0.333 | 0.111 | 0.067 | 0.333 | 0.333 | 0.333 | 8.8 | 11.4 |
| `bm25` | 0.200 | 0.067 | 0.040 | 0.200 | 0.200 | 0.200 | 8.2 | 9.3 |
| `semantic` | 0.967 | 0.322 | 0.200 | 0.973 | 0.980 | 0.980 | 744.8 | 887.0 |
| `hybrid` | 0.967 | 0.322 | 0.200 | 0.973 | 0.980 | 0.980 | 719.6 | 843.5 |

#### Breakdown by Query Category

| Category (10 queries each) | Mode | P@1 | MRR | nDCG@5 | Median (ms) |
| --- | --- | ---: | ---: | ---: | ---: |
| **exact-term** | `keyword` | **1.000** | **1.000** | **1.000** | 9.1 |
| **exact-term** | `bm25` | 0.600 | 0.600 | 0.600 | 8.6 |
| **exact-term** | `semantic` | 0.900 | 0.920 | 0.939 | 738.9 |
| **exact-term** | `hybrid` | 0.900 | 0.920 | 0.939 | 732.0 |
| **paraphrase** | `keyword` | 0.000 | 0.000 | 0.000 | 8.7 |
| **paraphrase** | `bm25` | 0.000 | 0.000 | 0.000 | 8.2 |
| **paraphrase** | `semantic` | **1.000** | **1.000** | **1.000** | 751.7 |
| **paraphrase** | `hybrid` | **1.000** | **1.000** | **1.000** | 721.7 |
| **mixed** | `keyword` | 0.000 | 0.000 | 0.000 | 8.4 |
| **mixed** | `bm25` | 0.000 | 0.000 | 0.000 | 7.5 |
| **mixed** | `semantic` | **1.000** | **1.000** | **1.000** | 720.5 |
| **mixed** | `hybrid` | **1.000** | **1.000** | **1.000** | 689.3 |

#### Zero-Network Verification (`sandbox-exec` with `(deny network*)`)

| Mode | Isolation Method | Result | Hits Returned | Latency (ms) |
| --- | --- | --- | ---: | ---: |
| `keyword` | `macos_sandbox_deny_network` | PASS | 1 | 16.8 |
| `bm25` | `macos_sandbox_deny_network` | PASS | 1 | 16.7 |
| `semantic` | `macos_sandbox_deny_network` | PASS | 5 | 817.6 |
| `hybrid` | `macos_sandbox_deny_network` | PASS | 5 | 746.2 |

### 4.3 Analysis of Findings

1. **Exact-term vs. Paraphrase trade-off**: `keyword` achieved 1.000 MRR on exact identifiers in ~9 ms but 0.000 on paraphrases and multi-turn mixed queries. Conversely, `semantic` achieved 1.000 MRR on both `paraphrase` and `mixed` queries, while slipping to rank 5 on an opaque alphanumeric token (`PR-418`, 0.920 exact-term MRR).
2. **Korean agglutinative morphology and FTS5**: `bm25` scored 0.600 on `exact-term` because Korean particles (`PR-418로`, `B2-407은`, `KATOK_EMBED_URL이랑`, `137로`) attach directly to ASCII/numeric tokens without whitespace, causing FTS5 `unicode61` to index them as a single token. Multi-word `mixed` queries also return 0 hits under FTS5's default conjunctive (`AND`) semantics when query terms span multiple speaker turns (different micro-chunks).
3. **Parent-window lifting in Hybrid RRF**: Lifting BM25 micro-chunk hits to parent windows cleanly reconciles the granularity mismatch with semantic search (verified by unit and integration tests in `tests/hybrid_behaviors.rs`). In the Korean synthetic benchmark, because FTS5 returned 0 hits for particle-attached IDs like `PR-418로`, RRF received no lexical candidate to boost `PR-418` above semantic's rank 5. Adding a trigram FTS5 index or incorporating substring fallback into the lexical leg of hybrid fusion is a clear next improvement.
4. **Latency & Offline Guarantee**: Lexical queries complete in under 10 ms; semantic and hybrid CLI invocations take ~720–745 ms (dominated by per-invocation ONNX runtime initialization, which can be amortized via the loopback `inl` daemon). Every search mode passes under macOS `sandbox-exec (deny network*)`.

---

## 5. Verification & Automated Tests

```bash
cargo fmt --all -- --check
cargo clippy --all-targets -- -D warnings
cargo test --all-targets
python3 scripts/verify_release_config.py
```

All tests use synthetic fixtures only (`tests/fixtures/kakao/`).
