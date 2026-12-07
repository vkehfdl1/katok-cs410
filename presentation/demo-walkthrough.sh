#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
CORPUS="$PROJECT_DIR/benchmark/corpus.jsonl"

if [[ -n "${CARGO_TARGET_DIR:-}" && -x "$CARGO_TARGET_DIR/release/lazykatok" ]]; then
  BIN="$CARGO_TARGET_DIR/release/lazykatok"
elif [[ -x "$PROJECT_DIR/target/release/lazykatok" ]]; then
  BIN="$PROJECT_DIR/target/release/lazykatok"
else
  BIN="$(command -v lazykatok || command -v katok)"
fi

DATA_DIR="$(mktemp -d -t katok-cs410-demo-XXXXXX)"
trap 'rm -rf "$DATA_DIR"' EXIT

echo "=== 1. Sync synthetic corpus into encrypted SQLCipher archive ==="
"$BIN" --data-dir "$DATA_DIR" sync --source fixture "$CORPUS" --json

echo ""
echo "=== 2. Build local semantic index (embeddinggemma-300m-q4) ==="
"$BIN" --data-dir "$DATA_DIR" index --json

echo ""
echo "=== 3. Exact-term keyword search ==="
"$BIN" --data-dir "$DATA_DIR" search keyword "3333-00-9182741" --limit 2 --json

echo ""
echo "=== 4. Ranked BM25 (FTS5) search ==="
"$BIN" --data-dir "$DATA_DIR" search bm25 "ERR-5042" --limit 2 --json

echo ""
echo "=== 5. Local semantic search (Korean paraphrase) ==="
"$BIN" --data-dir "$DATA_DIR" search semantic "회식비 입금할 은행 계좌 어디로 보내야 해" --limit 2 --json

echo ""
echo "=== 6. Hybrid search (BM25 + Semantic RRF k=60) ==="
"$BIN" --data-dir "$DATA_DIR" search hybrid "ProctorU 시험 마감 시간과 준비물" --limit 2 --json

echo ""
echo "=== 7. Privacy-first redacted chunk inspection ==="
CHUNK_ID="$("$BIN" --data-dir "$DATA_DIR" search keyword "3333-00-9182741" --limit 1 --json \
  | python3 -c "import sys,json; print(json.load(sys.stdin)[0]['chunk_id'])")"
"$BIN" --data-dir "$DATA_DIR" chunk get "$CHUNK_ID" --redact --json

echo ""
echo "=== 8. Export Markdown transcript ==="
mkdir -p "$DATA_DIR/transcripts"
"$BIN" --data-dir "$DATA_DIR" transcript --chat chat-friends --since 2026-09-01T00:00:00Z --out "$DATA_DIR/transcripts" --json
head -n 20 "$DATA_DIR/transcripts"/*.md
