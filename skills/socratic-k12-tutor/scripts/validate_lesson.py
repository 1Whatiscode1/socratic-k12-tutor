#!/usr/bin/env python3
"""
Deterministic Lesson Spec & Generated HTML Validator for socratic-k12-tutor.

Validates:
  1. Structural schema integrity of lesson.json
  2. Anti-spoiler Socratic compliance (step-by-step unlocking, no answer dump in Step 0)
  3. K12 curriculum guardrail compliance (prevents higher-grade methods leaking into lower grades)
  4. Multi-method comparison completeness (最易理解法 & 考场最优解)
  5. Voice narration hygiene (warns on raw LaTeX inside spoken scripts)
  6. Rendered HTML CSP & Zero-CDN compliance (zero external <script>/<link>, zero eval/new Function)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


VALID_MODES = {"problem", "concept"}
VALID_ENGINES = {
    "geometry2d",
    "elementary_manipulative",
    "physics_sim",
    "chemistry_lab",
    "concept_map",
}

# Forbidden method terms by grade band (checked against teaching steps & methods, excluding negations like "严禁/不用")
GRADE_FORBIDDEN_TERMS: Dict[str, List[str]] = {
    "primary_low": ["一元一次方程", "二元一次方程", "设未知数", "解方程", "负数", "勾股定理", "导数", "洛必达"],
    "primary_mid": ["一元一次方程", "二元一次方程", "设未知数", "解方程", "勾股定理", "相似三角形", "导数", "洛必达", "平面向量"],
    "primary_high": ["二元一次方程组", "勾股定理", "相似三角形", "正弦定理", "余弦定理", "平面向量", "导数", "洛必达"],
    "middle_7": ["勾股定理", "一元二次方程", "二次函数", "平面向量", "正弦定理", "余弦定理", "导数", "洛必达"],
    "middle_8": ["二次函数", "平面向量", "正弦定理", "余弦定理", "导数", "洛必达", "化学平衡常数"],
    "middle_9": ["平面向量", "正弦定理", "余弦定理", "导数", "洛必达", "泰勒展开", "物质的量", "化学平衡常数"],
    "high_10": ["洛必达法则", "泰勒展开", "拉格朗日中值定理"],
    "high_11_12": ["洛必达法则直接", "泰勒展开直接"],
}

NEGATION_PREFIXES = ("严禁", "禁止", "不要", "不用", "不能", "切忌", "无需", "不要求", "拓展")


def _contains_forbidden_term(text: str, term: str) -> bool:
    """Return True if `term` appears in `text` without an immediate negation/guardrail context."""
    for match in re.finditer(re.escape(term), text):
        start = max(0, match.start() - 10)
        window = text[start : match.start()]
        if any(neg in window for neg in NEGATION_PREFIXES):
            continue
        return True
    return False


def validate_lesson_spec(lesson: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    """Validate a lesson spec dictionary. Returns (errors, warnings)."""
    errors: List[str] = []
    warnings: List[str] = []

    if not isinstance(lesson, dict):
        return ["lesson.json 顶层必须是 JSON 对象"], []

    # 1. Core fields
    for field in ("title", "mode", "subject", "grade", "problem", "visual", "steps"):
        if field not in lesson or not lesson[field]:
            errors.append(f"缺少必填字段: {field}")

    mode = lesson.get("mode")
    if mode and mode not in VALID_MODES:
        errors.append(f"无效的 mode: {mode}（仅支持 {', '.join(sorted(VALID_MODES))}）")

    visual = lesson.get("visual") or {}
    engine = visual.get("engine")
    if engine and engine not in VALID_ENGINES:
        errors.append(f"无效的 visual.engine: {engine}（支持: {', '.join(sorted(VALID_ENGINES))}）")

    grade = lesson.get("grade") or {}
    grade_code = grade.get("code", "")
    if not grade.get("label"):
        errors.append("grade.label 不能为空（须明确展示学生学段）")

    problem = lesson.get("problem") or {}
    if not problem.get("statement"):
        errors.append("problem.statement 不能为空")

    # 2. Anti-spoiler & Socratic steps check
    steps = lesson.get("steps") or []
    if not isinstance(steps, list) or len(steps) < 2:
        errors.append("steps 至少需要 2 步，以保证循序渐进引导而非直接甩答案")
    else:
        step0 = steps[0]
        prompt0 = str(step0.get("prompt") or "")
        for spoiler_kw in ("最终答案是", "答案是：", "正确答案是", "由此直接得出答案"):
            if spoiler_kw in prompt0:
                errors.append(f"Step 0 引导语涉嫌剧透答案（检测到 '{spoiler_kw}'），请改为启发式观察问题")

        for idx, s in enumerate(steps):
            if not s.get("title"):
                errors.append(f"steps[{idx}] 缺少 title")
            narration = str(s.get("narration") or "")
            if not narration.strip():
                warnings.append(f"steps[{idx}] 未提供口语化语音讲稿 narration，将回退朗读 prompt")
            elif "\\frac" in narration or "\\sqrt" in narration:
                warnings.append(f"steps[{idx}].narration 含有原始 LaTeX（如 \\frac/\\sqrt），建议改写为自然中文口语")

    # 3. Curriculum guardrail check (防超纲扫描)
    forbidden = GRADE_FORBIDDEN_TERMS.get(grade_code, [])
    if forbidden:
        texts_to_scan: List[Tuple[str, str]] = []
        for idx, s in enumerate(steps):
            combined = " ".join(str(s.get(k) or "") for k in ("title", "prompt", "hint", "revealText", "narration"))
            texts_to_scan.append((f"steps[{idx}]", combined))
        for idx, m in enumerate(lesson.get("methods") or []):
            # Validate method steps structure (either legacy string or rich v1.1 dict)
            m_steps = m.get("steps") or []
            step_texts: List[str] = []
            for s_idx, ms in enumerate(m_steps):
                if isinstance(ms, str):
                    step_texts.append(ms)
                elif isinstance(ms, dict):
                    if not str(ms.get("text") or "").strip():
                        errors.append(f"methods[{idx}].steps[{s_idx}] 为对象格式时缺少必填字段 text")
                    ms_narr = str(ms.get("narration") or "")
                    if "\\frac" in ms_narr or "\\sqrt" in ms_narr:
                        warnings.append(
                            f"methods[{idx}].steps[{s_idx}].narration 含有原始 LaTeX（如 \\frac/\\sqrt），建议改写为自然中文口语"
                        )
                    step_texts.append(
                        " ".join(
                            str(ms.get(k) or "")
                            for k in ("title", "text", "narration", "canvasCaption")
                        )
                    )
                else:
                    errors.append(f"methods[{idx}].steps[{s_idx}] 必须是字符串或步骤对象")

            # Skip explicitly isolated extension methods for guardrail scan
            tag = str(m.get("tag") or "")
            if "拓展" in tag:
                continue
            combined = " ".join([str(m.get("title") or ""), str(m.get("summary") or "")] + step_texts)
            texts_to_scan.append((f"methods[{idx}]", combined))

        for loc, text in texts_to_scan:
            for term in forbidden:
                if _contains_forbidden_term(text, term):
                    errors.append(f"【防超纲告警】学段 `{grade_code}` 的 {loc} 出现了超纲方法关键词 '{term}'")

    # 4. Multi-method comparison check (also validate method steps format even if grade has no forbidden terms)
    methods = lesson.get("methods") or []
    if not forbidden:
        for idx, m in enumerate(methods):
            for s_idx, ms in enumerate(m.get("steps") or []):
                if isinstance(ms, dict):
                    if not str(ms.get("text") or "").strip():
                        errors.append(f"methods[{idx}].steps[{s_idx}] 为对象格式时缺少必填字段 text")
                    ms_narr = str(ms.get("narration") or "")
                    if "\\frac" in ms_narr or "\\sqrt" in ms_narr:
                        warnings.append(
                            f"methods[{idx}].steps[{s_idx}].narration 含有原始 LaTeX（如 \\frac/\\sqrt），建议改写为自然中文口语"
                        )
                elif not isinstance(ms, str):
                    errors.append(f"methods[{idx}].steps[{s_idx}] 必须是字符串或步骤对象")

    if mode == "problem":
        if len(methods) < 2:
            warnings.append("题目模式建议提供至少 2 种解法（标注「最易理解法」与「考场最优解」）")
        else:
            tags = " ".join(str(m.get("tag") or "") for m in methods)
            if "最易理解" not in tags:
                warnings.append("多解法对比中建议明确标注一个「最易理解法」")
            if "最优" not in tags:
                warnings.append("多解法对比中建议明确标注一个「考场最优解」")

    return errors, warnings


def validate_rendered_html(html_content: str) -> Tuple[List[str], List[str]]:
    """Validate rendered self-contained HTML for Zero-CDN and CSP safety."""
    errors: List[str] = []
    warnings: List[str] = []

    if re.search(r'<script[^>]+src=["\']https?://', html_content, re.IGNORECASE):
        errors.append("HTML 包含外部 CDN <script src='http...'>，违反零外部 CDN 与 Antigravity CSP 规范")
    if re.search(r'<link[^>]+href=["\']https?://', html_content, re.IGNORECASE):
        errors.append("HTML 包含外部 CDN <link href='http...'>，违反零外部 CDN 规范")
    if re.search(r"\bnew\s+Function\s*\(", html_content):
        errors.append("HTML 包含 `new Function(...)`，可能被严格 CSP（无 unsafe-eval）或安全扫描拦截")
    if re.search(r"\beval\s*\(", html_content):
        errors.append("HTML 包含 `eval(...)`，违反安全与 CSP 规范")
    if "__LESSON_DATA_JSON__" in html_content:
        errors.append("HTML 中残留未替换的占位符 __LESSON_DATA_JSON__")
    if 'id="lesson-data-script"' not in html_content:
        errors.append("HTML 缺少内嵌 JSON 数据块 lesson-data-script")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate socratic-k12-tutor lesson.json and/or rendered HTML.")
    parser.add_argument("--spec", type=Path, help="Path to lesson.json")
    parser.add_argument("--html", type=Path, help="Path to rendered HTML file")
    args = parser.parse_args()

    if not args.spec and not args.html:
        parser.error("请至少提供 --spec 或 --html 之一")

    all_errors: List[str] = []
    all_warnings: List[str] = []

    if args.spec:
        data = json.loads(args.spec.read_text(encoding="utf-8"))
        errs, warns = validate_lesson_spec(data)
        all_errors.extend(errs)
        all_warnings.extend(warns)

    if args.html:
        html_text = args.html.read_text(encoding="utf-8")
        errs, warns = validate_rendered_html(html_text)
        all_errors.extend(errs)
        all_warnings.extend(warns)

    for w in all_warnings:
        print(f"[WARN] {w}")
    for e in all_errors:
        print(f"[ERROR] {e}")

    if all_errors:
        print(f"校验失败：{len(all_errors)} 项错误，{len(all_warnings)} 项警告。")
        return 1

    print(f"校验通过！0 项错误，{len(all_warnings)} 项警告。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
