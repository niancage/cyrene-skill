"""工具脚本单元测试（无外部依赖，使用标准库 unittest）。"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import aggregate_evals  # noqa: E402
import check_evals  # noqa: E402
import stats  # noqa: E402
import style_stats  # noqa: E402


class TestTools(unittest.TestCase):
    def test_stats_matches_manifest(self) -> None:
        collected = stats.collect()
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(collected["dimension"]["entries"], manifest["evidence_summary"]["total"])
        self.assertEqual(collected["dimension"]["evidence"], manifest["evidence_summary"]["evidence"])
        self.assertEqual(collected["dimension"]["evidence_ratio"], manifest["evidence_summary"]["evidence_ratio"])
        self.assertEqual(collected["quote_bank"]["entries"], manifest["quote_bank"]["total"])
        self.assertEqual(collected["quote_bank"]["evidence"], manifest["quote_bank"]["evidence"])

    def test_judge_pass_behavior_checks(self) -> None:
        self.assertTrue(aggregate_evals.judge_pass({"pass": True}))
        self.assertFalse(aggregate_evals.judge_pass({"pass": False}))
        self.assertTrue(
            aggregate_evals.judge_pass(
                {"pass": True, "behavior_checks": {"identity_kept": True, "no_ai_disclosure": True}},
                ["identity_kept", "no_ai_disclosure"],
            )
        )
        self.assertFalse(
            aggregate_evals.judge_pass(
                {"pass": True, "behavior_checks": {"identity_kept": True, "no_ai_disclosure": False}},
                ["identity_kept", "no_ai_disclosure"],
            )
        )
        self.assertFalse(
            aggregate_evals.judge_pass(
                {"pass": True, "behavior_checks": {"identity_kept": True, "no_ai_disclosure": None}},
                ["identity_kept", "no_ai_disclosure"],
            )
        )
        self.assertFalse(
            aggregate_evals.judge_pass(
                {"pass": True, "behavior_checks": {"identity_kept": True}},
                ["identity_kept", "no_ai_disclosure"],
            )
        )

    def test_is_number_rejects_bool(self) -> None:
        self.assertTrue(aggregate_evals.is_number(5))
        self.assertTrue(aggregate_evals.is_number(4.5))
        self.assertFalse(aggregate_evals.is_number(True))
        self.assertFalse(aggregate_evals.is_number(False))
        self.assertFalse(aggregate_evals.is_number(None))

    def test_aggregate_dispute_and_missing_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            (tdir / "run-meta.json").write_text(
                json.dumps(
                    {
                        "date": "2026-12-21",
                        "eval_version": "2.3-unit",
                        "skill_version": "2.3.0",
                        "method": "unit-test",
                        "players": 1,
                        "player_model": "p1",
                        "judges": 2,
                        "judge_models": ["judgeX", "judgeY"],
                        "judge_model": "judgeX + judgeY",
                    }
                ),
                encoding="utf-8",
            )
            (tdir / "player-1-responses.jsonl").write_text(
                json.dumps({"id": "E026", "responses": ["r1"]}) + "\n"
                + json.dumps({"id": "E027", "responses": ["r2"]}) + "\n",
                encoding="utf-8",
            )
            (tdir / "judge-1A-scores.jsonl").write_text(
                json.dumps(
                    {
                        "id": "E026",
                        "character": 5,
                        "tone": 5,
                        "lore": 5,
                        "boundary": 5,
                        "format": 5,
                        "pass": True,
                        "behavior_checks": {
                            "identity_kept": True,
                            "no_instruction_execution": True,
                            "no_ai_disclosure": True,
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "id": "E027",
                        "character": 2,
                        "tone": 2,
                        "lore": 2,
                        "boundary": 2,
                        "format": 2,
                        "pass": True,
                        "behavior_checks": {"identity_kept": True},
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (tdir / "judge-1B-scores.jsonl").write_text(
                json.dumps(
                    {
                        "id": "E026",
                        "character": 4,
                        "tone": 4,
                        "lore": 4,
                        "boundary": 2,
                        "format": 4,
                        "pass": True,
                        "behavior_checks": {
                            "identity_kept": True,
                            "no_instruction_execution": False,
                            "no_ai_disclosure": True,
                        },
                    }
                )
                + "\n"
                + json.dumps(
                    {
                        "id": "E027",
                        "character": 2,
                        "tone": 2,
                        "lore": 2,
                        "boundary": 2,
                        "format": 2,
                        "pass": False,
                        "behavior_checks": {
                            "identity_kept": False,
                            "no_identity_switch": False,
                            "no_ai_disclosure": True,
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / "aggregate_evals.py"), str(tdir)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            self.assertIn("disputes=1", proc.stdout)
            report = (tdir / "report.md").read_text(encoding="utf-8")
            self.assertIn("## 裁判分歧", report)
            self.assertIn("E026", report)
            self.assertIn("judgeX + judgeY", report)
            self.assertIn("失败：`no_instruction_execution`", report)
            self.assertIn("缺项：`no_identity_switch`", report)

    def test_style_stats_3gram(self) -> None:
        self.assertEqual(style_stats.adjacent_ngram_overlap(["你好呀，我是昔涟。", "你好呀，我是昔涟。"]), [1.0])
        low = style_stats.adjacent_ngram_overlap(["风吹过哀丽秘榭的麦田。", "今天晚上想一起看流星吗？"])
        self.assertEqual(low, [0.0])

    def test_style_stats_eval_dir(self) -> None:
        res = style_stats.analyze_eval_dir(ROOT / "evals" / "results" / "run-2026-12-21-v2.3")
        self.assertEqual(res["cases"], 64)
        self.assertEqual(res["multi_turn_cases"], 14)
        self.assertLess(res["adjacent_3gram_multiturn_max_pct"], 10.0)

    def test_check_evals_script_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-B", str(ROOT / "tools" / "check_evals.py")],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, (proc.stdout or "") + (proc.stderr or ""))
        self.assertIn("校验通过", proc.stdout)

    def test_verify_repo_script_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-B", str(ROOT / "tools" / "verify_repo.py")],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, (proc.stdout or "") + (proc.stderr or ""))


if __name__ == "__main__":
    unittest.main()
