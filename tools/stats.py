#!/usr/bin/env python3
"""统计角色包里的证据标记，输出可复现的表格。

用法：
    python tools/stats.py
    python tools/stats.py --json

统计范围：
1. 维度文件：profile / personality / interaction / memory / relations
2. 台词库：quotes.md（V/P/B/M 条目优先读取行内状态，未标注时按 transcribed 计；
   S/U/T/D/L 条目读取行内状态）

说明：
- 只统计形如 （`tag`...） 的证据标注，避免把规则说明里的标记名计入。
- 证据率 = (verbatim + transcribed + artifact) / 全部已标注条目。
- `unverified` / `paraphrase` / `synthetic` 不计入有效证据。
- 改完内容后重新运行本脚本，再把结果同步到 manifest.json 与 quality-report.md。
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    "profile.md",
    "personality.md",
    "interaction.md",
    "memory.md",
    "relations.md",
]
TAGS = [
    "verbatim",
    "transcribed",
    "artifact",
    "impression",
    "unverified",
    "paraphrase",
    "synthetic",
]
PATTERNS = {tag: re.compile(r"（\s*`%s`" % tag) for tag in TAGS}


def count_file(path: Path) -> dict[str, int]:
    text = path.read_text(encoding="utf-8")
    return {tag: len(PATTERNS[tag].findall(text)) for tag in TAGS}


def count_quote_bank(path: Path) -> dict[str, int]:
    """V/P/B/M 条目优先读取行内状态；未标注时按 transcribed 计。

    S/U/T/D/L 条目没有行内状态时不计入，避免把无标注条目误算为有效证据。
    """
    counts = {tag: 0 for tag in TAGS}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not re.match(r"- \*\*[VPBMSUTDL]\d+", line):
            continue
        match = re.search(r"（`(verbatim|transcribed|unverified|paraphrase|synthetic)`", line)
        if match:
            counts[match.group(1)] += 1
        elif re.match(r"- \*\*[VPBM]\d+", line):
            counts["transcribed"] += 1
    return counts


def summarize(counts: dict[str, int]) -> dict:
    total = sum(counts.values())
    evidence = counts["verbatim"] + counts["transcribed"] + counts["artifact"]
    ratio = evidence / total if total else 0.0
    return {
        "counts": counts,
        "entries": total,
        "evidence": evidence,
        "evidence_ratio": round(ratio, 3),
    }


def collect() -> dict:
    rows: dict[str, dict[str, int]] = {}
    totals = {tag: 0 for tag in TAGS}

    for name in FILES:
        counts = count_file(ROOT / name)
        rows[name] = counts
        for tag in TAGS:
            totals[tag] += counts[tag]

    quote_counts = count_quote_bank(ROOT / "quotes.md")

    return {
        "files": rows,
        "dimension": summarize(totals),
        "quote_bank": summarize(quote_counts),
        "excluded": {
            "examples/unverified_examples.md": "unverified 示例，不计入维度文件证据率",
            "quotes.md": "单独统计，不重复计入维度文件",
        },
    }


def print_table(title: str, summary: dict) -> None:
    counts = summary["counts"]
    header = f"{title:<20}" + "".join(f"{tag:>13}" for tag in TAGS)
    print(header)
    print("-" * len(header))
    print(f"{'合计':<20}" + "".join(f"{counts[tag]:>13}" for tag in TAGS))
    print(
        f"条目 {summary['entries']} / 有效证据 {summary['evidence']} / "
        f"证据率 {summary['evidence_ratio']:.3f}"
    )


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    result = collect()
    if "--json" in sys.argv:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("== 维度文件 ==")
        print_table("维度合计", result["dimension"])
        print()
        print("== 台词库 ==")
        print_table("quotes.md", result["quote_bank"])
        print()
        print("注：unverified / paraphrase / synthetic 不计入有效证据。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
