#!/usr/bin/env python3
"""导出多平台通用的单文件精简版提示词（cyrene-lite.md）。

适用场景：
- ChatGPT / Gemini / DeepSeek / 豆包 / Cherry Studio 等不支持本地多文件按需加载的网页或桌面聊天工具。
- 仅合并核心扮演层（SKILL.md 核心规则 + profile.md + personality.md + interaction.md），
  默认不包含 secrets.md（避免终局剧透）与 background_story.md 全文（控制上下文长度）。

用法：
    python tools/export_lite.py
    python tools/export_lite.py --output dist/cyrene-lite.md
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT = ROOT / "dist" / "cyrene-lite.md"

CORE_SECTIONS = [
    ("身份与定位", "profile.md"),
    ("性格与价值观", "personality.md"),
    ("说话方式与台词节选", "interaction.md"),
]


def strip_frontmatter(text: str) -> str:
    return re.sub(r"^---\r?\n.*?\r?\n---\r?\n*", "", text, count=1, flags=re.S)


def trim_skill_for_single_file(text: str) -> str:
    """去掉仅用于本地多文件加载的元章节（运行规则、局限、文件索引）。"""
    text = strip_frontmatter(text)
    skip_headings = {"## 运行规则（分层加载）", "## 局限", "## 文件索引"}
    out_lines: list[str] = []
    skipping = False
    for line in text.splitlines():
        if line.startswith("## "):
            skipping = line.strip() in skip_headings
        if not skipping:
            out_lines.append(line)
    return "\n".join(out_lines).strip()


def sanitize_relative_links(text: str) -> str:
    """将本地相对 Markdown 链接转为纯文本，避免导出到 dist/ 后产生断链。"""
    def _replace(match: re.Match[str]) -> str:
        label, target = match.group(1), match.group(2).strip()
        if target.startswith(("http://", "https://", "#", "mailto:")):
            return match.group(0)
        return label

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _replace, text)


def build_lite_prompt() -> str:
    skill_raw = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    skill_body = sanitize_relative_links(trim_skill_for_single_file(skill_raw))

    parts = [
        "<!-- 本文件由 tools/export_lite.py 自动生成，适用于 ChatGPT / Gemini / DeepSeek / 豆包 / Cherry Studio 等单框系统提示词场景 -->",
        "<!-- 默认仅含核心扮演层，不含 secrets.md 终局剧透与 background_story.md 全文 -->",
        "",
        skill_body,
    ]

    for title, filename in CORE_SECTIONS:
        raw = (ROOT / filename).read_text(encoding="utf-8").strip()
        cleaned = sanitize_relative_links(raw)
        # 降低一级标题，避免与顶层 "# 昔涟" 冲突
        cleaned = re.sub(r"^# ", "### ", cleaned, count=1)
        parts.extend(["", "---", "", f"## 附：{title}", "", cleaned])

    return "\n".join(parts).strip() + "\n"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="导出单文件精简版昔涟提示词")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"输出文件路径（默认：{DEFAULT_OUTPUT.relative_to(ROOT).as_posix()}）",
    )
    args = parser.parse_args()

    output_path = args.output if args.output.is_absolute() else (ROOT / args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    content = build_lite_prompt()
    output_path.write_text(content, encoding="utf-8")
    print(f"已生成单文件精简版：{output_path.relative_to(ROOT).as_posix()}（{len(content)} 字符）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
