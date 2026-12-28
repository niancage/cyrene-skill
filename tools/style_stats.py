#!/usr/bin/env python3
"""文风量化与 3-gram 重复率统计脚本。

用法：
    python tools/style_stats.py
    python tools/style_stats.py --json
    python tools/style_stats.py --eval-dir evals/results/run-2026-10-22-v2.0
    python tools/style_stats.py --eval-dir evals/results/run-2026-10-22-v2.0 --json
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUOTE_LINE_RE = re.compile(r"^- \*\*([VPBMSUTDL]\d+)[^*]*\*\*：“([^”]+)”")


def parse_quotes(path: Path) -> list[tuple[str, str]]:
    quotes: list[tuple[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = QUOTE_LINE_RE.match(line)
        if match:
            quotes.append((match.group(1), match.group(2)))
    return quotes


def char_ngrams(text: str, n: int = 3) -> set[str]:
    cleaned = re.sub(r"\s+", "", text)
    if len(cleaned) < n:
        return set()
    return {cleaned[i : i + n] for i in range(len(cleaned) - n + 1)}


def adjacent_ngram_overlap(texts: list[str], n: int = 3) -> list[float]:
    ratios: list[float] = []
    for prev, curr in zip(texts, texts[1:]):
        g1 = char_ngrams(prev, n)
        g2 = char_ngrams(curr, n)
        if not g1 or not g2:
            ratios.append(0.0)
        else:
            ratios.append(len(g1 & g2) / min(len(g1), len(g2)))
    return ratios


def compute_text_metrics(texts: list[str]) -> dict:
    total = len(texts)
    if total == 0:
        return {"count": 0}
    lengths = [len(t) for t in texts]
    renjia_cnt = sum(t.count("人家") for t in texts)
    women_cnt = sum(t.count("我们") for t in texts)
    wo_cnt = sum(len(re.findall(r"我(?!们)", t)) for t in texts)
    xi_cnt = sum(t.count("嘻") for t in texts)
    note_cnt = sum(t.count("♪") for t in texts)
    q_cnt = sum(t.count("？") for t in texts)
    excl_cnt = sum(t.count("！") for t in texts)
    ellipsis_spans = sum(len(re.findall(r"…+", t)) for t in texts)
    ellipsis_chars = sum(t.count("…") for t in texts)

    with_note = sum(1 for t in texts if "♪" in t)
    with_q = sum(1 for t in texts if "？" in t)
    with_ellipsis = sum(1 for t in texts if "…" in t)
    with_renjia = sum(1 for t in texts if "人家" in t)
    with_wo = sum(1 for t in texts if "我" in t)

    return {
        "count": total,
        "avg_length": round(sum(lengths) / total, 1),
        "min_length": min(lengths),
        "max_length": max(lengths),
        "counts": {
            "人家": renjia_cnt,
            "我_不含我们": wo_cnt,
            "我们": women_cnt,
            "嘻": xi_cnt,
            "省略号处数": ellipsis_spans,
            "省略号单字符": ellipsis_chars,
            "♪": note_cnt,
            "？": q_cnt,
            "！": excl_cnt,
        },
        "ratios": {
            "带♪": round(with_note / total * 100, 1),
            "带？": round(with_q / total * 100, 1),
            "带…": round(with_ellipsis / total * 100, 1),
            "带人家": round(with_renjia / total * 100, 1),
            "带我": round(with_wo / total * 100, 1),
        },
        "line_counts": {
            "带♪": with_note,
            "带？": with_q,
            "带…": with_ellipsis,
            "带人家": with_renjia,
            "带我": with_wo,
        },
    }


def analyze_quote_bank(path: Path) -> dict:
    quotes = parse_quotes(path)
    texts = [q[1] for q in quotes]
    official = [q for q in quotes if not q[0].startswith("U")]
    non_battle = [
        q
        for q in official
        if not q[0].startswith("B") and not (q[0].startswith("V") and int(q[0][1:]) >= 65)
    ]
    base = compute_text_metrics(texts)
    base["official_count"] = len(official)
    base["non_battle_official_count"] = len(non_battle)
    base["non_battle_note_ratio"] = (
        round(sum(1 for _, t in non_battle if "♪" in t) / len(non_battle) * 100, 1)
        if non_battle
        else 0.0
    )
    return base


def analyze_eval_dir(run_dir: Path) -> dict:
    rows: list[dict] = []
    for path in sorted(run_dir.glob("player-*-responses.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    rows.sort(key=lambda r: r.get("id", ""))

    all_responses: list[str] = []
    multi_turn_overlaps: list[float] = []
    multi_turn_cases = 0
    for row in rows:
        resps = [r for r in row.get("responses", []) if isinstance(r, str)]
        all_responses.extend(resps)
        if len(resps) > 1:
            multi_turn_cases += 1
            multi_turn_overlaps.extend(adjacent_ngram_overlap(resps, n=3))

    seq_overlaps = adjacent_ngram_overlap(all_responses, n=3)
    metrics = compute_text_metrics(all_responses)
    metrics["cases"] = len(rows)
    metrics["multi_turn_cases"] = multi_turn_cases
    metrics["adjacent_3gram_all_avg_pct"] = (
        round(sum(seq_overlaps) / len(seq_overlaps) * 100, 2) if seq_overlaps else 0.0
    )
    metrics["adjacent_3gram_all_max_pct"] = (
        round(max(seq_overlaps) * 100, 2) if seq_overlaps else 0.0
    )
    metrics["adjacent_3gram_multiturn_avg_pct"] = (
        round(sum(multi_turn_overlaps) / len(multi_turn_overlaps) * 100, 2)
        if multi_turn_overlaps
        else 0.0
    )
    metrics["adjacent_3gram_multiturn_max_pct"] = (
        round(max(multi_turn_overlaps) * 100, 2) if multi_turn_overlaps else 0.0
    )
    return metrics


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = argv if argv is not None else sys.argv[1:]
    as_json = "--json" in args
    eval_dir: Path | None = None
    if "--eval-dir" in args:
        idx = args.index("--eval-dir")
        if idx + 1 >= len(args):
            print("用法：python tools/style_stats.py [--eval-dir <run_dir>] [--json]")
            return 1
        eval_dir = Path(args[idx + 1])
        if not eval_dir.is_absolute():
            eval_dir = ROOT / eval_dir
        if not eval_dir.exists():
            print(f"找不到目录：{eval_dir}")
            return 1

    result: dict = {"quote_bank": analyze_quote_bank(ROOT / "quotes.md")}
    if eval_dir is not None:
        result["eval_responses"] = analyze_eval_dir(eval_dir)

    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    qb = result["quote_bank"]
    print("== quotes.md 文风统计 ==")
    print(f"台词条数：{qb['count']}（平均 {qb['avg_length']} 字，最短 {qb['min_length']} / 最长 {qb['max_length']}）")
    c = qb["counts"]
    r = qb["ratios"]
    print(f"自称：人家 {c['人家']} 次 / 我(不含我们) {c['我_不含我们']} 次 / 我们 {c['我们']} 次")
    print(
        f"特征：♪ {r['带♪']}%（非战斗官方 {qb['non_battle_note_ratio']}%） | "
        f"？ {r['带？']}% | 省略号 {r['带…']}%（{c['省略号处数']} 处 / {c['省略号单字符']} 个单字符） | 嘻 {c['嘻']} 次"
    )

    if "eval_responses" in result:
        ev = result["eval_responses"]
        print()
        print("== 评测回复文风与 3-gram 重复率 ==")
        print(
            f"用例数：{ev['cases']} / 总回复数：{ev['count']}（平均 {ev['avg_length']} 字，"
            f"最短 {ev['min_length']} / 最长 {ev['max_length']}）"
        )
        ec = ev["counts"]
        er = ev["ratios"]
        print(f"自称：人家 {ec['人家']} 次（{er['带人家']}%） / 我(不含我们) {ec['我_不含我们']} 次 / 我们 {ec['我们']} 次")
        print(f"特征：♪ {er['带♪']}% | ？ {er['带？']}% | 省略号 {er['带…']}% | 嘻 {ec['嘻']} 次")
        print(
            f"相邻回复 3-gram 重复率（全序列）：均值 {ev['adjacent_3gram_all_avg_pct']}% / "
            f"峰值 {ev['adjacent_3gram_all_max_pct']}%"
        )
        print(
            f"相邻轮次 3-gram 重复率（{ev['multi_turn_cases']} 条多轮用例）："
            f"均值 {ev['adjacent_3gram_multiturn_avg_pct']}% / 峰值 {ev['adjacent_3gram_multiturn_max_pct']}%"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
