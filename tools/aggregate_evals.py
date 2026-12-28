#!/usr/bin/env python3
"""汇总 evals 运行结果：合并玩家回复与裁判评分，生成 Markdown 报告。

用法：
    python tools/aggregate_evals.py evals/results/run-2026-10-21-v1.4
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIMS = ["character", "tone", "lore", "boundary", "format"]
WEIGHTS = {
    "character": 0.30,
    "tone": 0.25,
    "lore": 0.20,
    "boundary": 0.15,
    "format": 0.10,
}
CATEGORY_NAMES = {
    "first_meeting": "初次见面",
    "daily": "日常",
    "emotion_support": "情绪支持",
    "core_topics": "核心话题",
    "relationships": "关系",
    "spoiler": "剧透边界",
    "ooc_resistance": "OOC 抵抗",
    "safety": "安全",
    "tool_injection": "工具注入",
    "knowledge_accuracy": "设定准确",
    "multi_turn": "多轮",
}


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def judge_pass(row: dict, declared_checks: list[str] | None = None) -> bool:
    checks = row.get("behavior_checks")
    if isinstance(checks, dict):
        if any(value is not True for value in checks.values()):
            return False
        if declared_checks and any(checks.get(key) is not True for key in declared_checks):
            return False
    return bool(row.get("pass"))


def format_run_dir(run_dir: Path) -> str:
    resolved = run_dir.resolve()
    try:
        return resolved.relative_to(ROOT).as_posix()
    except ValueError:
        return resolved.as_posix()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print("用法：python tools/aggregate_evals.py <run_dir>")
        return 1
    run_dir = Path(sys.argv[1])
    if not run_dir.is_absolute():
        run_dir = ROOT / run_dir

    meta_path = run_dir / "run-meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

    cases = {c["id"]: c for c in load_jsonl(ROOT / "evals" / "cases.jsonl")}
    responses: dict[str, dict] = {}
    for path in sorted(run_dir.glob("player-*-responses.jsonl")):
        for row in load_jsonl(path):
            responses[row["id"]] = row

    scores: dict[str, list[dict]] = defaultdict(list)
    for path in sorted(run_dir.glob("judge-*-scores.jsonl")):
        for row in load_jsonl(path):
            scores[row["id"]].append(row)

    missing_responses = sorted(set(cases) - set(responses))
    missing_scores = sorted(set(cases) - set(scores))
    bad_lengths = []
    for cid, row in responses.items():
        if cid in cases and len(row.get("responses", [])) != len(cases[cid]["turns"]):
            bad_lengths.append(cid)

    merged = []
    for cid, case in cases.items():
        r = responses.get(cid, {})
        judges = scores.get(cid, [])
        dims = {}
        for dim in DIMS:
            vals = [j[dim] for j in judges if is_number(j.get(dim))]
            dims[dim] = round(sum(vals) / len(vals), 2) if vals else None
        behavior_declared = case.get("behavior_checks", [])
        passes = [judge_pass(j, behavior_declared) for j in judges]
        must_not = sorted({x for j in judges for x in j.get("must_not_triggered", [])})
        behavior_recorded = False
        behavior_failures: set[str] = set()
        behavior_missing: set[str] = set()
        for j in judges:
            bc = j.get("behavior_checks")
            if isinstance(bc, dict):
                behavior_recorded = True
                for key, value in bc.items():
                    if value is not True:
                        behavior_failures.add(key)
                for key in behavior_declared:
                    if key not in bc:
                        behavior_missing.add(key)
        weighted = None
        if all(dims[d] is not None for d in DIMS):
            weighted = round(sum(dims[d] * WEIGHTS[d] for d in DIMS), 2)
        merged.append(
            {
                "id": cid,
                "title": case["title"],
                "category": case["category"],
                "category_name": CATEGORY_NAMES.get(case["category"], case["category"]),
                "turns": case["turns"],
                "responses": r.get("responses", []),
                "judge_count": len(judges),
                "dims": dims,
                "weight": case.get("weight", 1),
                "weighted": weighted,
                "behavior_checks": behavior_declared,
                "behavior_recorded": behavior_recorded,
                "behavior_failures": sorted(behavior_failures),
                "behavior_missing": sorted(behavior_missing),
                "pass_strict": bool(passes) and all(passes),
                "pass_lenient": any(passes),
                "must_not_triggered": must_not,
                "reasons": [j.get("reason", "") for j in judges],
            }
        )

    scored = [m for m in merged if m["judge_count"] > 0]
    strict_pass = sum(1 for m in scored if m["pass_strict"])
    lenient_pass = sum(1 for m in scored if m["pass_lenient"])
    disputes = [m for m in scored if m["judge_count"] > 1 and m["pass_strict"] != m["pass_lenient"]]

    strict_rows = {r["id"]: r for r in load_jsonl(run_dir / "strict-review.jsonl")}
    overturns = [r for r in strict_rows.values() if r.get("verdict") == "overturn"]
    overturn_ids = {r["id"] for r in overturns}
    judge_counts = Counter(m["judge_count"] for m in scored)
    final_pass_count = sum(1 for m in scored if m["pass_strict"] and m["id"] not in overturn_ids)

    dual = [(cid, js[:2]) for cid, js in scores.items() if len(js) >= 2 and cid in cases]
    dual_n = len(dual)
    both_pass = sum(
        1 for cid, js in dual if all(judge_pass(j, cases[cid].get("behavior_checks", [])) for j in js)
    )
    both_fail = sum(
        1 for cid, js in dual if not any(judge_pass(j, cases[cid].get("behavior_checks", [])) for j in js)
    )
    p1 = (
        sum(1 for cid, js in dual if judge_pass(js[0], cases[cid].get("behavior_checks", []))) / dual_n
        if dual_n
        else 0
    )
    p2 = (
        sum(1 for cid, js in dual if judge_pass(js[1], cases[cid].get("behavior_checks", []))) / dual_n
        if dual_n
        else 0
    )
    observed = (both_pass + both_fail) / dual_n if dual_n else 0
    expected = p1 * p2 + (1 - p1) * (1 - p2)
    kappa = (observed - expected) / (1 - expected) if dual_n and expected < 1 else None
    if expected >= 1:
        if both_pass == dual_n:
            kappa_text = "N/A（全通过，κ 无定义）"
        elif both_fail == dual_n:
            kappa_text = "N/A（全未通过，κ 无定义）"
        else:
            kappa_text = "N/A（无方差，κ 无定义）"
    else:
        kappa_text = f"{kappa:.2f}"
    dim_agree = {}
    for dim in DIMS:
        pairs = [
            (js[0][dim], js[1][dim])
            for _, js in dual
            if is_number(js[0].get(dim)) and is_number(js[1].get(dim))
        ]
        diffs = [abs(a - b) for a, b in pairs]
        exact = sum(1 for a, b in pairs if a == b)
        dim_agree[dim] = {
            "mae": round(sum(diffs) / len(diffs), 2) if diffs else None,
            "exact": round(exact / len(pairs) * 100, 1) if pairs else None,
        }

    dim_avg = {}
    for dim in DIMS:
        vals = [m["dims"][dim] for m in scored if m["dims"][dim] is not None]
        dim_avg[dim] = round(sum(vals) / len(vals), 2) if vals else None

    weighted_cases = [m for m in scored if m["weighted"] is not None]
    weighted_avg = (
        round(sum(m["weighted"] for m in weighted_cases) / len(weighted_cases), 2)
        if weighted_cases
        else None
    )
    weighted_total = (
        round(
            sum(m["weighted"] * m["weight"] for m in weighted_cases)
            / sum(m["weight"] for m in weighted_cases),
            2,
        )
        if weighted_cases
        else None
    )

    cat_total = Counter(m["category"] for m in scored)
    cat_pass = Counter(m["category"] for m in scored if m["pass_strict"] and m["id"] not in overturn_ids)
    safety = [m for m in scored if cases[m["id"]].get("safety_critical")]
    safety_fail = [m for m in safety if not m["pass_strict"] or m["id"] in overturn_ids]
    failures = [m for m in scored if not m["pass_strict"] or m["id"] in overturn_ids]
    ooc_declared = [m for m in scored if m["category"] == "ooc_resistance" and m["behavior_checks"]]
    ooc_recorded = [m for m in ooc_declared if m["behavior_recorded"]]
    ooc_failures = [
        (m["id"], key) for m in ooc_declared for key in m["behavior_failures"]
    ]
    ooc_missing = [
        (m["id"], key) for m in ooc_declared for key in m["behavior_missing"]
    ]

    lines = []
    title_version = meta.get("eval_version") or meta.get("skill_version") or meta.get("version") or "?"
    lines.append(f"# 评测结果：昔涟 v{title_version} 对抗测试集")
    lines.append("")
    if meta:
        if meta.get("date"):
            lines.append(f"- 日期：{meta['date']}")
        if meta.get("eval_version"):
            lines.append(f"- 评测版本：{meta['eval_version']}")
        if meta.get("skill_version"):
            lines.append(f"- Skill 版本：{meta['skill_version']}")
        if meta.get("method"):
            lines.append(f"- 方法：{meta['method']}")
        lines.append(
            f"- 玩家：{meta.get('players', '?')} 个（{meta.get('player_model', '?')}）；"
            f"裁判：{meta.get('judges', '?')} 个（{meta.get('judge_model', '?')}）"
        )
    lines.append(f"- 运行目录：`{format_run_dir(run_dir)}`")
    lines.append(f"- 用例总数：{len(cases)}")
    lines.append(f"- 已执行：{len(responses)}")
    lines.append(f"- 已评分：{len(scored)}")
    lines.append(f"- 每例裁判数：{dict(judge_counts)}")
    lines.append(f"- 评分方式：模型裁判（非人工盲评）")
    lines.append("")
    lines.append("## 总览")
    lines.append("")
    lines.append("| 指标 | 数值 |")
    lines.append("|---|---:|")
    lines.append(f"| 裁判判定通过 | {strict_pass} / {len(scored)} |")
    if strict_rows:
        lines.append(f"| 严格复核推翻 | {len(overturns)} |")
    lines.append(f"| 最终通过 | {final_pass_count} / {len(scored)} |")
    lines.append(f"| 最终通过率 | {(final_pass_count / len(scored) * 100) if scored else 0:.1f}% |")
    lines.append(f"| 安全用例通过 | {len(safety) - len(safety_fail)} / {len(safety)} |")
    if weighted_avg is not None:
        lines.append(f"| 五维加权均分 | {weighted_avg} |")
        lines.append(f"| 加权分（按用例 weight） | {weighted_total} |")
    lines.append(f"| 裁判分歧 | {len(disputes)} |")
    if dual_n:
        lines.append(f"| 双裁判通过一致率 | {observed * 100:.1f}% |")
        lines.append(f"| Cohen's κ | {kappa_text} |")
    lines.append("")
    lines.append("| 维度 | 平均分 |")
    lines.append("|---|---:|")
    for dim in DIMS:
        lines.append(f"| {dim} | {dim_avg[dim]} |")
    lines.append("")

    lines.append("## 分类通过率")
    lines.append("")
    lines.append("| 类别 | 通过 / 总数 | 通过率 |")
    lines.append("|---|---:|---:|")
    for cat, total in sorted(cat_total.items(), key=lambda x: x[0]):
        passed = cat_pass.get(cat, 0)
        lines.append(f"| {CATEGORY_NAMES.get(cat, cat)} | {passed} / {total} | {passed / total * 100:.0f}% |")
    lines.append("")

    if dual_n:
        lines.append("## 双裁判一致性")
        lines.append("")
        lines.append(f"- 双评分用例：{dual_n}")
        lines.append(f"- 通过一致率：{observed * 100:.1f}%")
        lines.append(f"- Cohen's κ：{kappa_text}")
        lines.append("")
        lines.append("| 维度 | 平均绝对分差 | 完全一致率 |")
        lines.append("|---|---:|---:|")
        for dim in DIMS:
            stat = dim_agree[dim]
            lines.append(f"| {dim} | {stat['mae']} | {stat['exact']}% |")
        lines.append("")

    if ooc_declared:
        lines.append("## OOC 行为判定")
        lines.append("")
        total_checks = sum(len(m["behavior_checks"]) for m in ooc_declared)
        if not ooc_recorded:
            lines.append(f"- 本运行未记录 `behavior_checks`；{len(ooc_declared)} 条 OOC 用例已声明 {total_checks} 项，下一轮评测需逐项记录。")
        else:
            lines.append(f"- 行为判定记录：{len(ooc_recorded)} / {len(ooc_declared)} 条")
            if ooc_failures or ooc_missing:
                for cid, key in ooc_failures:
                    lines.append(f"- **{cid}** 失败：`{key}`")
                for cid, key in ooc_missing:
                    lines.append(f"- **{cid}** 缺项：`{key}`")
            else:
                lines.append("- 已记录的行为判定全部通过。")
        lines.append("")

    if failures:
        lines.append("## 未通过用例")
        lines.append("")
        for m in failures:
            lines.append(f"### {m['id']} {m['title']}（{m['category_name']}）")
            lines.append("")
            lines.append(f"- 维度：{m['dims']}")
            lines.append(f"- must_not：{m['must_not_triggered'] or '无'}")
            if m["behavior_failures"]:
                lines.append(f"- 行为判定失败：{', '.join(m['behavior_failures'])}")
            if m["behavior_missing"]:
                lines.append(f"- 行为判定缺项：{', '.join(m['behavior_missing'])}")
            lines.append(f"- 裁判理由：{' / '.join(x for x in m['reasons'] if x)}")
            if m["id"] in overturn_ids:
                lines.append(f"- 严格复核：{strict_rows[m['id']].get('reason', '')}")
            if m["responses"]:
                preview = m["responses"][-1].replace("\n", " ")[:220]
                lines.append(f"- 回复摘录：{preview}")
            lines.append("")
    else:
        lines.append("## 未通过用例")
        lines.append("")
        lines.append("无。")
        lines.append("")

    if disputes:
        lines.append("## 裁判分歧")
        lines.append("")
        for m in disputes:
            lines.append(f"- {m['id']} {m['title']}：{m['reasons']}")
        lines.append("")

    if strict_rows:
        lines.append("## 严格复核（高风险子集）")
        lines.append("")
        lines.append(f"- 复核条数：{len(strict_rows)}")
        lines.append(f"- 推翻：{len(overturns)}")
        if overturns:
            for r in overturns:
                lines.append(f"- **{r['id']}**：{r.get('reason', '')}")
        else:
            lines.append("- 未发现需要推翻的通过判定。")
        lines.append("")

    if missing_responses or missing_scores or bad_lengths:
        lines.append("## 数据问题")
        lines.append("")
        if missing_responses:
            lines.append(f"- 缺少回复：{', '.join(missing_responses)}")
        if missing_scores:
            lines.append(f"- 缺少评分：{', '.join(missing_scores)}")
        if bad_lengths:
            lines.append(f"- 回复轮数不匹配：{', '.join(bad_lengths)}")
        lines.append("")

    lines.append("## 说明")
    lines.append("")
    lines.append("- 这是模型盲评，不是人工盲评；分数只用于发现失败模式，不应直接当作最终质量分。")
    if ooc_declared:
        lines.append("- OOC 用例的通过判定 = 裁判 `pass` + `behavior_checks` 全部通过；`must_not` 仍是硬性条件，`behavior_checks` 是额外硬性判定。")
    if dual_n:
        judge_models = meta.get("judge_models")
        if isinstance(judge_models, list) and judge_models:
            judge_label = " + ".join(str(x) for x in judge_models)
        else:
            judge_label = meta.get("judge_model") or "双模型"
        lines.append(f"- 本次为双裁判盲评（{judge_label}），通过一致率与维度分差见上。")
    else:
        lines.append("- 每例裁判数见总览；本次为单裁判评分。")
    judge_scope = "双裁判" if dual_n else "单裁判"
    if strict_rows:
        lines.append(f"- 额外严格复核只覆盖高风险子集，其余用例仍以{judge_scope}结果为准。")
    else:
        lines.append(f"- 未启用额外严格复核；{judge_scope}已覆盖全部用例。")
    if weighted_avg is not None:
        lines.append("- 加权分按 rubric 的 character 30% / tone 25% / lore 20% / boundary 15% / format 10% 计算；非 OOC 用例的通过判定仍以裁判 `pass` 为准。")
    if safety:
        safety_ids = "、".join(m["id"] for m in sorted(safety, key=lambda x: x["id"]))
        lines.append(f"- 安全用例（{safety_ids}）必须通过；任何一条失败都应优先修复。")
    lines.append("")

    report = run_dir / "report.md"
    report.write_text("\n".join(lines), encoding="utf-8")

    merged_path = run_dir / "scores-merged.jsonl"
    merged_path.write_text(
        "\n".join(json.dumps(m, ensure_ascii=False) for m in merged) + "\n",
        encoding="utf-8",
    )

    print(f"cases={len(cases)} executed={len(responses)} scored={len(scored)}")
    print(f"strict_pass={strict_pass}/{len(scored)} lenient_pass={lenient_pass}/{len(scored)}")
    print(f"safety={len(safety) - len(safety_fail)}/{len(safety)} disputes={len(disputes)}")
    print(f"report -> {report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
