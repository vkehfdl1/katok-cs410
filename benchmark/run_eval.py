import argparse
from datetime import datetime
import json
import math
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
def resolve_default_bin() -> Path:
    target_dir = os.environ.get("CARGO_TARGET_DIR")
    if target_dir:
        candidate = Path(target_dir) / "release" / "lazykatok"
        if candidate.exists():
            return candidate
    for candidate in [
        BASE_DIR.parent / "target" / "release" / "lazykatok",
        BASE_DIR.parent / "target" / "release" / "katok",
    ]:
        if candidate.exists():
            return candidate
    which_bin = shutil.which("lazykatok") or shutil.which("katok")
    return Path(which_bin) if which_bin else Path("lazykatok")


DEFAULT_BIN = resolve_default_bin()
MODES = ["keyword", "bm25", "semantic", "hybrid"]


def run_cmd(cmd: list[str], env: dict[str, str] | None = None) -> tuple[subprocess.CompletedProcess, float]:
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return proc, elapsed_ms


def parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def build_episode_matcher(episodes: dict) -> list[tuple[str, str, datetime, datetime]]:
    out = []
    for ep_id, info in episodes.items():
        out.append((ep_id, info["chat_id"], parse_ts(info["started_at"]), parse_ts(info["ended_at"])))
    return out


def match_hit_to_episode(hit: dict, ep_ranges: list[tuple[str, str, datetime, datetime]]) -> str | None:
    chat_id = hit.get("chat_id")
    started_raw = hit.get("started_at")
    ended_raw = hit.get("ended_at")
    if not started_raw or not ended_raw:
        return None
    started = parse_ts(started_raw)
    ended = parse_ts(ended_raw)
    for ep_id, ep_chat, ep_start, ep_end in ep_ranges:
        if chat_id == ep_chat and not (ended < ep_start or started > ep_end):
            return ep_id
    return None


def precision_at_k(ranked_episodes: list[str | None], relevant: dict[str, int], k: int) -> float:
    top_k = ranked_episodes[:k]
    if not top_k:
        return 0.0
    hits = sum(1 for ep in top_k if ep is not None and relevant.get(ep, 0) > 0)
    return hits / k


def reciprocal_rank(ranked_episodes: list[str | None], relevant: dict[str, int]) -> float:
    for idx, ep in enumerate(ranked_episodes, start=1):
        if ep is not None and relevant.get(ep, 0) > 0:
            return 1.0 / idx
    return 0.0


def ndcg_at_k(ranked_episodes: list[str | None], relevant: dict[str, int], k: int) -> float:
    dcg = 0.0
    for idx, ep in enumerate(ranked_episodes[:k], start=1):
        rel = relevant.get(ep, 0) if ep is not None else 0
        if rel > 0:
            dcg += (2**rel - 1) / math.log2(idx + 1)
    ideal_rels = sorted(relevant.values(), reverse=True)[:k]
    idcg = sum((2**rel - 1) / math.log2(idx + 1) for idx, rel in enumerate(ideal_rels, start=1))
    return (dcg / idcg) if idcg > 0 else 0.0


def deduplicate_episodes(hits: list[dict], ep_ranges: list[tuple[str, str, datetime, datetime]]) -> list[str | None]:
    seen = set()
    ranked = []
    for hit in hits:
        ep_id = match_hit_to_episode(hit, ep_ranges)
        if ep_id is not None:
            if ep_id in seen:
                continue
            seen.add(ep_id)
        ranked.append(ep_id)
    return ranked


def verify_zero_network(binary: Path, data_dir: Path, base_env: dict[str, str]) -> dict:
    isolated_env = dict(base_env)
    isolated_env["http_proxy"] = "http://127.0.0.1:1"
    isolated_env["https_proxy"] = "http://127.0.0.1:1"
    isolated_env["HTTP_PROXY"] = "http://127.0.0.1:1"
    isolated_env["HTTPS_PROXY"] = "http://127.0.0.1:1"
    isolated_env["NO_PROXY"] = ""

    use_sandbox = platform.system() == "Darwin" and shutil.which("sandbox-exec") is not None
    checks = {}
    for mode in MODES:
        cmd = [str(binary), "--data-dir", str(data_dir), "search", mode, "ERR-5042", "--limit", "5", "--json"]
        if use_sandbox:
            cmd = ["sandbox-exec", "-p", "(version 1)(allow default)(deny network*)"] + cmd
        proc, ms = run_cmd(cmd, env=isolated_env)
        ok = proc.returncode == 0
        hit_count = 0
        if ok:
            try:
                hit_count = len(json.loads(proc.stdout))
            except Exception:
                ok = False
        checks[mode] = {
            "passed": ok,
            "method": "macos_sandbox_deny_network" if use_sandbox else "unreachable_proxy",
            "hit_count": hit_count,
            "latency_ms": round(ms, 2),
        }
    return checks


def aggregate_metrics(rows: list[dict]) -> dict:
    if not rows:
        return {}
    latencies = [r["latency_ms"] for r in rows]
    sorted_lat = sorted(latencies)
    p95_idx = min(len(sorted_lat) - 1, math.ceil(0.95 * len(sorted_lat)) - 1)
    return {
        "n": len(rows),
        "p_at_1": round(statistics.mean(r["p_at_1"] for r in rows), 4),
        "p_at_3": round(statistics.mean(r["p_at_3"] for r in rows), 4),
        "p_at_5": round(statistics.mean(r["p_at_5"] for r in rows), 4),
        "mrr": round(statistics.mean(r["mrr"] for r in rows), 4),
        "ndcg_at_5": round(statistics.mean(r["ndcg_at_5"] for r in rows), 4),
        "ndcg_at_10": round(statistics.mean(r["ndcg_at_10"] for r in rows), 4),
        "latency_median_ms": round(statistics.median(latencies), 2),
        "latency_mean_ms": round(statistics.mean(latencies), 2),
        "latency_p95_ms": round(sorted_lat[p95_idx], 2),
    }


def render_markdown(report: dict) -> str:
    lines = [
        "# CS 410 katok Synthetic Benchmark Results",
        "",
        f"- **Corpus**: {report['corpus']['messages']} synthetic messages across {report['corpus']['episodes']} conversation episodes (Korean + mixed Korean/English)",
        f"- **Queries**: {report['corpus']['queries']} queries (10 exact-term, 10 paraphrase, 10 mixed)",
        f"- **Embedder**: `{report['embedder']}`",
        f"- **Sync time**: {report['timings_ms']['sync']:.1f} ms | **Index time**: {report['timings_ms']['index']:.1f} ms",
        "",
        "## Overall Retrieval Quality & Latency (30 queries, parent-window level)",
        "",
        "| Mode | P@1 | P@3 | P@5 | MRR | nDCG@5 | nDCG@10 | Median (ms) | p95 (ms) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for mode in MODES:
        m = report["overall"][mode]
        lines.append(
            f"| `{mode}` | {m['p_at_1']:.3f} | {m['p_at_3']:.3f} | {m['p_at_5']:.3f} | "
            f"{m['mrr']:.3f} | {m['ndcg_at_5']:.3f} | {m['ndcg_at_10']:.3f} | "
            f"{m['latency_median_ms']:.1f} | {m['latency_p95_ms']:.1f} |"
        )

    lines.extend(["", "## Breakdown by Query Category (MRR / nDCG@5 / P@1)", ""])
    for cat in ["exact-term", "paraphrase", "mixed"]:
        lines.extend(
            [
                f"### {cat} (10 queries)",
                "",
                "| Mode | P@1 | MRR | nDCG@5 | nDCG@10 | Median (ms) |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for mode in MODES:
            m = report["by_category"][cat][mode]
            lines.append(
                f"| `{mode}` | {m['p_at_1']:.3f} | {m['mrr']:.3f} | {m['ndcg_at_5']:.3f} | "
                f"{m['ndcg_at_10']:.3f} | {m['latency_median_ms']:.1f} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Zero-Network Search Verification",
            "",
            "| Mode | Isolation Method | Passed | Hits Returned | Latency (ms) |",
            "| --- | --- | --- | ---: | ---: |",
        ]
    )
    for mode in MODES:
        z = report["zero_network"][mode]
        status = "PASS" if z["passed"] else "FAIL"
        lines.append(
            f"| `{mode}` | `{z['method']}` | {status} | {z['hit_count']} | {z['latency_ms']:.1f} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bin", type=Path, default=DEFAULT_BIN)
    parser.add_argument("--embedder", type=str, default="local")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()

    binary = args.bin.resolve()
    if not binary.exists():
        print(f"Binary not found: {binary}", file=sys.stderr)
        sys.exit(1)

    corpus_path = BASE_DIR / "corpus.jsonl"
    queries_path = BASE_DIR / "queries.json"
    with queries_path.open("r", encoding="utf-8") as f:
        qdata = json.load(f)

    episodes = qdata["episodes"]
    queries = qdata["queries"]
    ep_ranges = build_episode_matcher(episodes)

    env = dict(os.environ)
    env["KATOK_EMBEDDER"] = args.embedder

    with tempfile.TemporaryDirectory(prefix="katok-cs410-eval-") as tmp:
        data_dir = Path(tmp)
        sync_proc, sync_ms = run_cmd(
            [str(binary), "--data-dir", str(data_dir), "sync", "--source", "fixture", str(corpus_path), "--json"],
            env=env,
        )
        if sync_proc.returncode != 0:
            print("sync failed:", sync_proc.stdout, sync_proc.stderr, file=sys.stderr)
            sys.exit(1)

        index_proc, index_ms = run_cmd(
            [str(binary), "--data-dir", str(data_dir), "index", "--json"],
            env=env,
        )
        if index_proc.returncode != 0:
            print("index failed:", index_proc.stdout, index_proc.stderr, file=sys.stderr)
            sys.exit(1)

        per_mode_rows = {m: [] for m in MODES}
        per_cat_rows = {cat: {m: [] for m in MODES} for cat in ["exact-term", "paraphrase", "mixed"]}

        for q in queries:
            for mode in MODES:
                proc, ms = run_cmd(
                    [
                        str(binary),
                        "--data-dir",
                        str(data_dir),
                        "search",
                        mode,
                        q["query"],
                        "--limit",
                        str(args.limit),
                        "--json",
                    ],
                    env=env,
                )
                if proc.returncode != 0:
                    print(f"search {mode} failed on {q['query_id']}:", proc.stdout, proc.stderr, file=sys.stderr)
                    sys.exit(1)
                hits = json.loads(proc.stdout)
                ranked_eps = deduplicate_episodes(hits, ep_ranges)
                row = {
                    "query_id": q["query_id"],
                    "category": q["category"],
                    "query": q["query"],
                    "p_at_1": precision_at_k(ranked_eps, q["relevant"], 1),
                    "p_at_3": precision_at_k(ranked_eps, q["relevant"], 3),
                    "p_at_5": precision_at_k(ranked_eps, q["relevant"], 5),
                    "mrr": reciprocal_rank(ranked_eps, q["relevant"]),
                    "ndcg_at_5": ndcg_at_k(ranked_eps, q["relevant"], 5),
                    "ndcg_at_10": ndcg_at_k(ranked_eps, q["relevant"], 10),
                    "latency_ms": round(ms, 2),
                    "top_episodes": ranked_eps[:5],
                }
                per_mode_rows[mode].append(row)
                per_cat_rows[q["category"]][mode].append(row)

        zero_net = verify_zero_network(binary, data_dir, env)

    msg_count = sum(len(ep["message_ids"]) for ep in episodes.values())
    report = {
        "binary": str(binary),
        "embedder": args.embedder,
        "corpus": {
            "messages": msg_count,
            "episodes": len(episodes),
            "queries": len(queries),
        },
        "timings_ms": {
            "sync": round(sync_ms, 2),
            "index": round(index_ms, 2),
        },
        "overall": {m: aggregate_metrics(per_mode_rows[m]) for m in MODES},
        "by_category": {
            cat: {m: aggregate_metrics(per_cat_rows[cat][m]) for m in MODES}
            for cat in ["exact-term", "paraphrase", "mixed"]
        },
        "zero_network": zero_net,
        "per_query": per_mode_rows,
    }

    results_json = BASE_DIR / "results.json"
    with results_json.open("w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    results_md = BASE_DIR / "RESULTS.md"
    md_text = render_markdown(report)
    results_md.write_text(md_text, encoding="utf-8")
    print(md_text)


if __name__ == "__main__":
    main()
