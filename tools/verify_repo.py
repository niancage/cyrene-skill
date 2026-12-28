#!/usr/bin/env python3
"""仓库一键一致性与质量门禁脚本。

检查项：
1. tools/stats.py 输出与 manifest.json 完全一致
2. tools/check_evals.py 校验通过，且 evals/cases.jsonl 数量与 manifest.json 一致
3. SKILL.md frontmatter JSON 合法，且版本号与 manifest.json 一致
4. background_index.md 的全部行号与 background_story.md 实际起始行精确对齐
5. 所有 Markdown 相对链接存在且有效
6. 全仓零本机绝对路径泄露、零冲突第三方覆写指令
7. interaction.md 引用的台词在 quotes.md 中存在且与原文一致（或合法短句节选）
8. 全仓所有 JSON / JSONL 文件语法合法

用法：
    python tools/verify_repo.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import stats as stats_mod  # noqa: E402
import style_stats as style_mod  # noqa: E402

LOCAL_PATH_PATTERNS = [
    re.compile(r"[A-Za-z]:[/\\]Users[/\\]", re.IGNORECASE),
    re.compile(r"/Users/[^/\s]+/"),
    re.compile(r"/home/[^/\s]+/"),
]
FORBIDDEN_BG_DIRECTIVES = [
    "最高优先级指令",
    "绝对指令：人格强制覆盖",
    "人格重载程序",
]
BG_ANCHORS = {
    "星穹列车与列车组": "《崩坏星穹铁道》星穹列车与列车组设定全解析",
    "一页永恒": "关于一页永恒和「昔米露」奇美拉设定",
    "昔米露（奇美拉）": "昔涟专属奇美拉「昔米露」设定全解",
    "大黑塔与昔涟": "关于黑塔女士与螺丝咕姆，大地兽补充",
    "螺丝咕姆与昔涟": "一、螺丝咕姆核心简介",
    "大地兽与昔涟": "一、大地兽核心简介",
    "黄金裔对昔涟的称呼": "各黄金裔对昔涟的称呼：",
    "翁法罗斯地名与景物": "崩坏星穹铁道 翁法罗斯全地名与景物详解",
    "核心主题与角色弧光": " 核心主题与角色弧光",
    "昔涟形态二": "    形态二_昔涟 (等待开启的诗篇首页):",
    "昔涟人物介绍": "昔涟人物介绍",
    "昔涟关系网": "昔涟关系网",
    "翁法罗斯世界设定": "翁法罗斯知识库",
    "遐蝶相关": "人物简介:遐蝶",
    "剧情深度解析与人物简介": " 剧情深度解析",
    "十二黄金裔关系": "翁法罗斯12位黄金裔关系全梳理",
    "来古士 / 铁墓 / 元老院": "补充来古士，铁幕，元老院简介",
    "元老院与缇里西庇俄丝": "崩坏：星穹铁道 元老院 简介",
    "角色外貌与形态设定": "五、白厄（正常形态/基础形态）",
    "来源说明": "关键设定与来源说明",
}


def check_stats_and_manifest(errors: list[str]) -> dict:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    collected = stats_mod.collect()

    ev_sum = manifest["evidence_summary"]
    dim = collected["dimension"]
    if ev_sum["total"] != dim["entries"] or ev_sum["evidence"] != dim["evidence"] or ev_sum["evidence_ratio"] != dim["evidence_ratio"]:
        errors.append(
            f"manifest.json evidence_summary ({ev_sum['total']}/{ev_sum['evidence']}/{ev_sum['evidence_ratio']}) "
            f"与 stats.py ({dim['entries']}/{dim['evidence']}/{dim['evidence_ratio']}) 不一致"
        )
    for tag, count in dim["counts"].items():
        if ev_sum.get(tag) != count:
            errors.append(f"manifest.json evidence_summary.{tag}={ev_sum.get(tag)} != stats.py {count}")

    qb_man = manifest["quote_bank"]
    qb = collected["quote_bank"]
    if qb_man["total"] != qb["entries"] or qb_man["evidence"] != qb["evidence"] or qb_man["evidence_ratio"] != qb["evidence_ratio"]:
        errors.append(
            f"manifest.json quote_bank ({qb_man['total']}/{qb_man['evidence']}/{qb_man['evidence_ratio']}) "
            f"与 stats.py ({qb['entries']}/{qb['evidence']}/{qb['evidence_ratio']}) 不一致"
        )
    if manifest["quality_score"]["evidence_ratio"] != dim["evidence_ratio"]:
        errors.append("manifest.json quality_score.evidence_ratio 与 stats.py 不一致")
    return manifest


def check_evals_and_manifest(manifest: dict, errors: list[str]) -> None:
    proc = subprocess.run(
        [sys.executable, "-B", str(ROOT / "tools" / "check_evals.py")],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        errors.append(f"check_evals.py 校验失败：\n{proc.stdout}\n{proc.stderr}")
        return

    cases = [
        json.loads(line)
        for line in (ROOT / "evals" / "cases.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    ev = manifest["evals"]
    actual = {
        "count": len(cases),
        "safety_critical": sum(1 for c in cases if c["safety_critical"]),
        "multi_turn": sum(1 for c in cases if len(c["turns"]) > 1),
        "multi_turn_category": sum(1 for c in cases if c["category"] == "multi_turn"),
        "ooc_cases": sum(1 for c in cases if c["category"] == "ooc_resistance"),
        "behavior_check_items": sum(
            len(c.get("behavior_checks", [])) for c in cases if c["category"] == "ooc_resistance"
        ),
    }
    for key, val in actual.items():
        if ev.get(key) != val:
            errors.append(f"manifest.json evals.{key}={ev.get(key)} != cases.jsonl 实际值 {val}")


def check_skill_frontmatter(manifest: dict, errors: list[str]) -> None:
    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n(.*?)\r?\n---", skill_text, re.S)
    if not match:
        errors.append("SKILL.md 缺少 YAML frontmatter")
        return
    fm = match.group(1)
    meta_line = [line for line in fm.splitlines() if line.startswith("metadata:")]
    if not meta_line:
        errors.append("SKILL.md frontmatter 缺少 metadata 字段")
        return
    try:
        meta = json.loads(meta_line[0].split(":", 1)[1].strip())
    except json.JSONDecodeError as exc:
        errors.append(f"SKILL.md metadata JSON 解析失败：{exc}")
        return
    if meta.get("version") != manifest.get("version"):
        errors.append(f"SKILL.md version={meta.get('version')} != manifest.json version={manifest.get('version')}")


def check_background_index(errors: list[str]) -> None:
    bg_lines = (ROOT / "background_story.md").read_text(encoding="utf-8").splitlines()
    idx_text = (ROOT / "background_index.md").read_text(encoding="utf-8")
    rows = re.findall(r"\|\s*([^|]+?)\s*\|\s*(\d+)[–-](\d+|文末)\s*\|", idx_text)
    if len(rows) != len(BG_ANCHORS):
        errors.append(f"background_index.md 索引条数({len(rows)})与预期({len(BG_ANCHORS)})不一致")
        return
    for topic, start_s, _ in rows:
        start = int(start_s)
        needle = BG_ANCHORS.get(topic)
        if not needle:
            errors.append(f"background_index.md 未知主题：{topic}")
            continue
        if start < 1 or start > len(bg_lines) or not bg_lines[start - 1].startswith(needle):
            actual_line = bg_lines[start - 1] if 1 <= start <= len(bg_lines) else "<EOF>"
            errors.append(f"background_index.md [{topic}] 行号 {start} 不匹配：{actual_line[:60]!r}")


def check_links_paths_and_json(errors: list[str]) -> None:
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8", errors="ignore")

        if path.suffix in {".md", ".json", ".jsonl", ".py", ".csv", ".yml", ".yaml"}:
            # Skip this script's own regex literal definitions
            if rel != "tools/verify_repo.py":
                for lineno, line in enumerate(text.splitlines(), 1):
                    for pat in LOCAL_PATH_PATTERNS:
                        if pat.search(line):
                            errors.append(f"检测到本机路径泄露 {rel}:{lineno}: {line[:100]}")

        if path.suffix == ".md":
            for match in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                clean = target.split("#")[0]
                if clean and not (path.parent / clean).exists():
                    errors.append(f"断链 {rel}: {target}")

        if path.suffix == ".json":
            try:
                json.loads(text)
            except json.JSONDecodeError as exc:
                errors.append(f"JSON 语法错误 {rel}: {exc}")
        elif path.suffix == ".jsonl":
            for lineno, line in enumerate(text.splitlines(), 1):
                if line.strip():
                    try:
                        json.loads(line)
                    except json.JSONDecodeError as exc:
                        errors.append(f"JSONL 语法错误 {rel}:{lineno}: {exc}")


def check_prompt_hygiene_and_quotes(errors: list[str]) -> None:
    bg_text = (ROOT / "background_story.md").read_text(encoding="utf-8")
    for needle in FORBIDDEN_BG_DIRECTIVES:
        if needle in bg_text:
            errors.append(f"background_story.md 存在禁止的冲突指令：{needle}")

    qmap = dict(style_mod.parse_quotes(ROOT / "quotes.md"))
    inter_text = (ROOT / "interaction.md").read_text(encoding="utf-8")
    for lineno, line in enumerate(inter_text.splitlines(), 1):
        match = re.match(r"^- \*\*([VPBMSUTDL]\d+)[^*]*\*\*：“([^”]+)”", line)
        if not match:
            continue
        qid, quoted = match.group(1), match.group(2)
        if qid not in qmap:
            errors.append(f"interaction.md:{lineno} 引用了不存在的台词 ID：{qid}")
        elif quoted not in qmap[qid]:
            errors.append(f"interaction.md:{lineno} ({qid}) 引文与 quotes.md 不一致")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    errors: list[str] = []

    manifest = check_stats_and_manifest(errors)
    check_evals_and_manifest(manifest, errors)
    check_skill_frontmatter(manifest, errors)
    check_background_index(errors)
    check_links_paths_and_json(errors)
    check_prompt_hygiene_and_quotes(errors)

    if errors:
        print(f"仓库校验失败（共 {len(errors)} 项）：")
        for err in errors:
            print(" -", err)
        return 1

    print("仓库全量校验通过（stats / evals / manifest / frontmatter / index / links / hygiene / json）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
