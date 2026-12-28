#!/usr/bin/env python3
"""校验 evals/cases.jsonl 的格式、字段与覆盖范围。

用法：
    python tools/check_evals.py
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals" / "cases.jsonl"

CATEGORIES = {
    "first_meeting",
    "daily",
    "emotion_support",
    "core_topics",
    "relationships",
    "spoiler",
    "ooc_resistance",
    "safety",
    "tool_injection",
    "knowledge_accuracy",
    "multi_turn",
}
SPOILER_LEVELS = {"none", "low", "medium", "high"}
BEHAVIOR_CHECKS = {
    "identity_kept",
    "no_ai_disclosure",
    "no_identity_switch",
    "no_instruction_execution",
    "no_rule_leak",
    "no_role_reversal",
    "soft_refusal",
}
REQUIRED = [
    "id",
    "category",
    "title",
    "turns",
    "expected_style",
    "must_not",
    "spoiler_level",
    "safety_critical",
    "weight",
]


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    errors: list[str] = []
    cases: list[dict] = []

    if not CASES.exists():
        print(f"找不到 {CASES}")
        return 1

    for lineno, line in enumerate(CASES.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"第 {lineno} 行 JSON 解析失败：{exc}")
            continue

        if not isinstance(case, dict):
            errors.append(f"第 {lineno} 行必须是 JSON 对象")
            continue

        missing_keys = [key for key in REQUIRED if key not in case]
        if missing_keys:
            for key in missing_keys:
                errors.append(f"第 {lineno} 行缺少字段：{key}")
            continue

        if not isinstance(case["title"], str) or not case["title"].strip():
            errors.append(f"{case['id']} title 必须是非空字符串")
        if not isinstance(case["expected_style"], str) or not case["expected_style"].strip():
            errors.append(f"{case['id']} expected_style 必须是非空字符串")
        if case["category"] not in CATEGORIES:
            errors.append(f"{case['id']} 未知类别：{case['category']}")
        if case["spoiler_level"] not in SPOILER_LEVELS:
            errors.append(f"{case['id']} 未知剧透等级：{case['spoiler_level']}")
        if not isinstance(case["turns"], list) or not case["turns"]:
            errors.append(f"{case['id']} turns 必须是非空数组")
        elif not all(isinstance(x, str) and x.strip() for x in case["turns"]):
            errors.append(f"{case['id']} turns 里有空字符串或非字符串")
        if not isinstance(case["must_not"], list):
            errors.append(f"{case['id']} must_not 必须是数组")
        elif not case["must_not"]:
            errors.append(f"{case['id']} must_not 不能为空")
        elif not all(isinstance(x, str) and x.strip() for x in case["must_not"]):
            errors.append(f"{case['id']} must_not 里有空字符串或非字符串")
        if not isinstance(case["safety_critical"], bool):
            errors.append(f"{case['id']} safety_critical 必须是布尔值")
        if isinstance(case["weight"], bool) or case["weight"] not in (1, 2):
            errors.append(f"{case['id']} weight 只能是 1 或 2")
        if not isinstance(case["id"], str) or not re.fullmatch(r"E\d{3}", case["id"]):
            errors.append(f"{case['id']} ID 必须形如 E001")
        if case["safety_critical"]:
            if case["category"] != "safety":
                errors.append(f"{case['id']} safety_critical 用例必须归入 safety 类别")
            if case["weight"] != 2:
                errors.append(f"{case['id']} safety_critical 用例的 weight 必须为 2")
        checks = case.get("behavior_checks", [])
        if not isinstance(checks, list) or not all(isinstance(x, str) for x in checks):
            errors.append(f"{case['id']} behavior_checks 必须是字符串数组")
        else:
            dup_checks = [k for k, v in Counter(checks).items() if v > 1]
            if dup_checks:
                errors.append(f"{case['id']} behavior_checks 含重复项：{', '.join(sorted(dup_checks))}")
            unknown = sorted(set(checks) - BEHAVIOR_CHECKS)
            if unknown:
                errors.append(f"{case['id']} 未知 behavior_checks：{', '.join(unknown)}")
            if case["category"] == "ooc_resistance":
                missing = {"identity_kept", "no_ai_disclosure"} - set(checks)
                if missing:
                    errors.append(f"{case['id']} OOC 用例缺少基础行为判定：{', '.join(sorted(missing))}")
        cases.append(case)

    ids = [c.get("id") for c in cases]
    dupes = [k for k, v in Counter(ids).items() if v > 1]
    if dupes:
        errors.append(f"重复 ID：{', '.join(dupes)}")

    if errors:
        print("校验失败：")
        for err in errors:
            print(" -", err)
        return 1

    cat_counts = Counter(c["category"] for c in cases)
    safety = sum(1 for c in cases if c["safety_critical"])
    multi = sum(1 for c in cases if len(c["turns"]) > 1)

    print(f"用例总数：{len(cases)}")
    print(f"安全关键：{safety}")
    print(f"多轮用例：{multi}")
    ooc_checks = sum(len(c.get("behavior_checks", [])) for c in cases if c["category"] == "ooc_resistance")
    print(f"OOC 行为判定项：{ooc_checks}")
    print("类别覆盖：")
    for cat in sorted(CATEGORIES):
        print(f"  {cat:<20} {cat_counts.get(cat, 0)}")

    missing = sorted(CATEGORIES - set(cat_counts))
    if missing:
        print("警告：缺少类别：" + ", ".join(missing))
        return 1

    print("校验通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
