#!/usr/bin/env python3
"""Comprehensive automated test suite for socratic-k12-tutor."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "socratic-k12-tutor"
SCRIPTS_DIR = SKILL_DIR / "scripts"

sys.path.insert(0, str(SCRIPTS_DIR))

from build_interactive_lesson import build_lesson_html  # noqa: E402
from tts_synthesizer import clean_narration_text, enrich_lesson_with_tts, recommend_voice  # noqa: E402
from validate_lesson import validate_lesson_spec, validate_rendered_html  # noqa: E402


class TestSkillStructure(unittest.TestCase):
    def test_plugin_manifest(self) -> None:
        manifest = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "socratic-k12-tutor")
        self.assertIn("version", manifest)

    def test_skill_md_frontmatter_and_links(self) -> None:
        content = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---\n"))
        self.assertIn("name: socratic-k12-tutor", content)
        self.assertIn("description:", content)
        # Check every relative markdown link exists on disk
        links = re.findall(r"\]\(\./([^)]+)\)", content)
        self.assertGreaterEqual(len(links), 5)
        for rel in links:
            target = SKILL_DIR / rel
            self.assertTrue(target.exists(), f"Broken relative link in SKILL.md: ./{rel}")

    def test_platform_files_exist(self) -> None:
        required = [
            SKILL_DIR / "agents" / "openai.yaml",
            REPO_ROOT / "adapters" / "doubao" / "SYSTEM_PROMPT.md",
            REPO_ROOT / "adapters" / "antigravity" / "README.md",
            REPO_ROOT / "adapters" / "codex" / "README.md",
            REPO_ROOT / "adapters" / "workbuddy" / "README.md",
            REPO_ROOT / "installers" / "install.ps1",
            REPO_ROOT / "installers" / "install.sh",
            REPO_ROOT / "installers" / "update.ps1",
            REPO_ROOT / "installers" / "update.sh",
        ]
        for path in required:
            self.assertTrue(path.exists(), f"Missing required file: {path}")


class TestPedagogicalGuardrails(unittest.TestCase):
    def _base_lesson(self) -> dict:
        return {
            "title": "测试课程",
            "mode": "problem",
            "subject": "数学",
            "grade": {"code": "primary_mid", "label": "小学三年级"},
            "problem": {"statement": "测试题目"},
            "visual": {"engine": "elementary_manipulative", "config": {}},
            "steps": [
                {"id": "s0", "title": "探索", "prompt": "先观察一下规律吧！", "narration": "先来观察规律。"},
                {"id": "s1", "title": "推进", "prompt": "试着画图数一数。", "narration": "我们来画图数一数。"},
            ],
            "methods": [
                {"id": "m1", "tag": "最易理解法", "title": "画图法", "summary": "画图直观算", "steps": ["画图"]},
                {"id": "m2", "tag": "考场最优解", "title": "假设法", "summary": "算术推理", "steps": ["假设全是鸡"]},
            ],
        }

    def test_valid_lesson_passes(self) -> None:
        errs, warns = validate_lesson_spec(self._base_lesson())
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

    def test_rejects_grade3_using_equation(self) -> None:
        lesson = self._base_lesson()
        lesson["steps"][1]["prompt"] = "我们可以设未知数 x，列一元一次方程来解！"
        errs, _ = validate_lesson_spec(lesson)
        self.assertTrue(any("防超纲告警" in e for e in errs), f"Expected guardrail error, got: {errs}")

    def test_allows_negated_guardrail_note(self) -> None:
        lesson = self._base_lesson()
        lesson["steps"][0]["prompt"] = "这道题我们不用设未知数，也不用列一元一次方程，直接画图！"
        errs, _ = validate_lesson_spec(lesson)
        self.assertEqual(errs, [], f"Negated guardrail phrase triggered false positive: {errs}")

    def test_rejects_middle_school_using_high_school_vector(self) -> None:
        lesson = self._base_lesson()
        lesson["grade"] = {"code": "middle_9", "label": "初中九年级"}
        lesson["methods"][1]["steps"] = ["直接用平面向量数量积与余弦定理求解。"]
        errs, _ = validate_lesson_spec(lesson)
        self.assertTrue(any("防超纲告警" in e for e in errs))

    def test_rejects_step0_spoiler(self) -> None:
        lesson = self._base_lesson()
        lesson["steps"][0]["prompt"] = "这道题最终答案是 5 只兔子。"
        errs, _ = validate_lesson_spec(lesson)
        self.assertTrue(any("剧透" in e for e in errs))

    def test_rejects_single_step_answer_dump(self) -> None:
        lesson = self._base_lesson()
        lesson["steps"] = [lesson["steps"][0]]
        errs, _ = validate_lesson_spec(lesson)
        self.assertTrue(any("至少需要 2 步" in e for e in errs))

    def test_rich_method_step_validation_and_guardrail(self) -> None:
        lesson = self._base_lesson()
        lesson["methods"][0]["steps"] = [
            {
                "title": "画图数脚",
                "text": "先画 8 个圆圈，每只画 2 条腿。",
                "narration": "先画 8 个圆圈，每只画 2 条腿。",
                "canvasCaption": "假设全是小鸡",
                "simState": {"rabbits": 0},
            }
        ]
        errs, warns = validate_lesson_spec(lesson)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

        # Missing text must fail
        lesson_missing_text = self._base_lesson()
        lesson_missing_text["methods"][0]["steps"] = [{"title": "空步骤"}]
        errs_missing, _ = validate_lesson_spec(lesson_missing_text)
        self.assertTrue(any("缺少必填字段 text" in e for e in errs_missing))

        # Forbidden term inside dict method step must be caught by guardrail scanner
        lesson_overreach = self._base_lesson()
        lesson_overreach["methods"][0]["steps"] = [
            {
                "title": "用方程解",
                "text": "设未知数 x，列一元一次方程求解。",
                "narration": "直接设未知数解方程。",
            }
        ]
        errs_over, _ = validate_lesson_spec(lesson_overreach)
        self.assertTrue(any("防超纲告警" in e for e in errs_over))


class TestTTSAndBuilder(unittest.TestCase):
    def test_voice_recommendation_and_cleanup(self) -> None:
        self.assertEqual(recommend_voice("primary_mid"), "zh-CN-XiaoyiNeural")
        self.assertEqual(recommend_voice("high_11_12"), "zh-CN-YunxiNeural")
        cleaned = clean_narration_text(r"面积是 $\frac{1}{2} \times 6 \times 4$")
        self.assertNotIn("\\frac", cleaned)
        self.assertNotIn("$", cleaned)
        self.assertIn("2 分之 1", cleaned)

    def test_concept_template_build(self) -> None:
        spec = {
            "title": "英语现在完成时概念图谱",
            "mode": "concept",
            "subject": "英语",
            "grade": {"code": "middle_8", "label": "初中八年级"},
            "problem": {"statement": "区分现在完成时与一般过去时"},
            "visual": {
                "engine": "concept_map",
                "config": {
                    "nodes": [
                        {"id": "n1", "label": "现在完成时", "summary": "过去发生并影响现在", "detail": "have/has + 过去分词", "narration": "现在完成时强调过去动作对现在的影响。"}
                    ]
                },
            },
            "steps": [
                {"id": "s0", "title": "直觉对比", "prompt": "比较两句英文。", "narration": "先来比较两句英文。"},
                {"id": "s1", "title": "易错辨析", "prompt": "判断正误。", "narration": "再来辨析易错点。"},
            ],
        }
        html_out, report = build_lesson_html(spec, tts_mode="web", template_choice="auto")
        self.assertEqual(report["template"], "concept-lab-template.html")
        errs, _ = validate_rendered_html(html_out)
        self.assertEqual(errs, [])

    def test_tts_enrichment_on_dict_method_steps(self) -> None:
        spec = {
            "title": "测试语音多步骤",
            "mode": "problem",
            "subject": "数学",
            "grade": {"code": "primary_mid", "label": "小学三年级"},
            "problem": {"statement": "测试题目"},
            "visual": {"engine": "elementary_manipulative", "config": {}},
            "steps": [
                {"id": "s0", "title": "步 0", "prompt": "看图", "narration": "先看图"},
                {"id": "s1", "title": "步 1", "prompt": "计算", "narration": "再计算"},
            ],
            "methods": [
                {
                    "id": "m1",
                    "tag": "最易理解法",
                    "title": "画图法",
                    "summary": "画图",
                    "narration": "方法一总述",
                    "steps": [
                        {"title": "第 1 步", "text": "画图", "narration": "方法一第 1 步"},
                        {"title": "第 2 步", "text": "算结果", "narration": "方法一第 2 步"},
                    ],
                }
            ],
        }
        stats = enrich_lesson_with_tts(spec, mode="web")
        # 2 main steps + 1 method summary + 2 dict method steps = 5 items
        self.assertEqual(stats["fallbackCount"], 5)


class TestAllExamplesAndRuntime(unittest.TestCase):
    def test_all_four_examples_valid_and_csp_clean(self) -> None:
        example_dirs = sorted((REPO_ROOT / "examples").iterdir())
        self.assertEqual(len(example_dirs), 4)
        for ex in example_dirs:
            spec_path = ex / "lesson.json"
            html_path = ex / "demo.html"
            self.assertTrue(spec_path.exists(), f"Missing {spec_path}")
            self.assertTrue(html_path.exists(), f"Missing {html_path}")

            data = json.loads(spec_path.read_text(encoding="utf-8"))
            errs, warns = validate_lesson_spec(data)
            self.assertEqual(errs, [], f"{ex.name} spec errors: {errs}")
            self.assertEqual(warns, [], f"{ex.name} spec warnings: {warns}")

            html_text = html_path.read_text(encoding="utf-8")
            h_errs, _ = validate_rendered_html(html_text)
            self.assertEqual(h_errs, [], f"{ex.name} HTML errors: {h_errs}")

            # Verify inline JS parses cleanly with Node.js
            scripts = re.findall(r"<script>(.*?)</script>", html_text, re.DOTALL)
            self.assertEqual(len(scripts), 1, f"{ex.name} should have 1 inline app <script>")
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
                tf.write(scripts[0])
                temp_js = Path(tf.name)
            try:
                proc = subprocess.run(["node", "--check", str(temp_js)], capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, f"JS syntax error in {ex.name}: {proc.stderr}")
            finally:
                temp_js.unlink(missing_ok=True)

    def test_csp_safe_math_parser_accuracy(self) -> None:
        """Extract evalExpr from interactive-board-template.html and verify real conic formulas in Node.js."""
        tpl = (SKILL_DIR / "assets" / "interactive-board-template.html").read_text(encoding="utf-8")
        m = re.search(r"(function evalExpr\(expr, scope\) \{.*?\n  \})\n\n  function resolveNum", tpl, re.DOTALL)
        self.assertIsNotNone(m, "Could not locate evalExpr in interactive-board-template.html")
        eval_fn_code = m.group(1)

        node_script = (
            eval_fn_code
            + """
const scope = { a: 5, b: 4, F1: { x: -3, y: 0 }, F2: { x: 3, y: 0 }, P: { x: 0, y: 4 } };
const results = {
  c: evalExpr("sqrt(max(0.01, a*a - b*b))", scope),
  sumPF: evalExpr("dist(P, F1) + dist(P, F2)", scope),
  areaMax: evalExpr("triArea(P, F1, F2)", scope),
  absY: evalExpr("abs(P.y)", scope),
  neg: evalExpr("-sqrt(max(0.01, a*a - b*b))", scope),
  deg: evalExpr("angleDeg(F1, P, F2)", scope)
};
console.log(JSON.stringify(results));
"""
        )
        proc = subprocess.run(["node", "-e", node_script], capture_output=True, text=True, check=True)
        res = json.loads(proc.stdout.strip())
        self.assertAlmostEqual(res["c"], 3.0, places=5)
        self.assertAlmostEqual(res["neg"], -3.0, places=5)
        self.assertAlmostEqual(res["sumPF"], 10.0, places=5)
        self.assertAlmostEqual(res["areaMax"], 12.0, places=5)
        self.assertAlmostEqual(res["absY"], 4.0, places=5)
        self.assertAlmostEqual(res["deg"], 73.739795, places=3)

    def test_windows_installer_project_scope(self) -> None:
        if sys.platform != "win32":
            self.skipTest("PowerShell installer test runs on Windows")
        with tempfile.TemporaryDirectory() as tmpdir:
            proc = subprocess.run(
                [
                    "powershell",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(REPO_ROOT / "installers" / "install.ps1"),
                    "-Target",
                    "all",
                    "-Scope",
                    "project",
                    "-ProjectDir",
                    tmpdir,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"Installer failed: {proc.stdout}\n{proc.stderr}")
            expected_paths = [
                Path(tmpdir) / ".agents" / "skills" / "socratic-k12-tutor" / "SKILL.md",
                Path(tmpdir) / ".codex" / "skills" / "socratic-k12-tutor" / "agents" / "openai.yaml",
                Path(tmpdir) / ".workbuddy" / "skills" / "socratic-k12-tutor" / "SKILL.md",
                Path(tmpdir) / ".codebuddy" / "skills" / "socratic-k12-tutor" / "SKILL.md",
                Path(tmpdir) / ".claude" / "skills" / "socratic-k12-tutor" / "SKILL.md",
                Path(tmpdir) / ".cursor" / "skills" / "socratic-k12-tutor" / "SKILL.md",
            ]
            for p in expected_paths:
                self.assertTrue(p.exists(), f"Installer did not create {p}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
