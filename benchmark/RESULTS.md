# CS 410 katok Synthetic Benchmark Results

- **Corpus**: 129 synthetic messages across 40 conversation episodes (Korean + mixed Korean/English)
- **Queries**: 30 queries (10 exact-term, 10 paraphrase, 10 mixed)
- **Embedder**: `local`
- **Sync time**: 20.1 ms | **Index time**: 1812.3 ms

## Overall Retrieval Quality & Latency (30 queries, parent-window level)

| Mode | P@1 | P@3 | P@5 | MRR | nDCG@5 | nDCG@10 | Median (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `keyword` | 0.333 | 0.111 | 0.067 | 0.333 | 0.333 | 0.333 | 8.8 | 11.4 |
| `bm25` | 0.200 | 0.067 | 0.040 | 0.200 | 0.200 | 0.200 | 8.2 | 9.3 |
| `semantic` | 0.967 | 0.322 | 0.200 | 0.973 | 0.980 | 0.980 | 744.8 | 887.0 |
| `hybrid` | 0.967 | 0.322 | 0.200 | 0.973 | 0.980 | 0.980 | 719.6 | 843.5 |

## Breakdown by Query Category (MRR / nDCG@5 / P@1)

### exact-term (10 queries)

| Mode | P@1 | MRR | nDCG@5 | nDCG@10 | Median (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `keyword` | 1.000 | 1.000 | 1.000 | 1.000 | 9.1 |
| `bm25` | 0.600 | 0.600 | 0.600 | 0.600 | 8.6 |
| `semantic` | 0.900 | 0.920 | 0.939 | 0.939 | 738.9 |
| `hybrid` | 0.900 | 0.920 | 0.939 | 0.939 | 732.0 |

### paraphrase (10 queries)

| Mode | P@1 | MRR | nDCG@5 | nDCG@10 | Median (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `keyword` | 0.000 | 0.000 | 0.000 | 0.000 | 8.7 |
| `bm25` | 0.000 | 0.000 | 0.000 | 0.000 | 8.2 |
| `semantic` | 1.000 | 1.000 | 1.000 | 1.000 | 751.7 |
| `hybrid` | 1.000 | 1.000 | 1.000 | 1.000 | 721.7 |

### mixed (10 queries)

| Mode | P@1 | MRR | nDCG@5 | nDCG@10 | Median (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `keyword` | 0.000 | 0.000 | 0.000 | 0.000 | 8.4 |
| `bm25` | 0.000 | 0.000 | 0.000 | 0.000 | 7.5 |
| `semantic` | 1.000 | 1.000 | 1.000 | 1.000 | 720.5 |
| `hybrid` | 1.000 | 1.000 | 1.000 | 1.000 | 689.3 |

## Zero-Network Search Verification

| Mode | Isolation Method | Passed | Hits Returned | Latency (ms) |
| --- | --- | --- | ---: | ---: |
| `keyword` | `macos_sandbox_deny_network` | PASS | 1 | 16.8 |
| `bm25` | `macos_sandbox_deny_network` | PASS | 1 | 16.7 |
| `semantic` | `macos_sandbox_deny_network` | PASS | 5 | 817.6 |
| `hybrid` | `macos_sandbox_deny_network` | PASS | 5 | 746.2 |
