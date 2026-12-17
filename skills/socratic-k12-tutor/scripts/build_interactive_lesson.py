#!/usr/bin/env python3
"""
Interactive Lesson HTML Builder for socratic-k12-tutor.

Takes a structured `lesson.json` specification, validates anti-spoiler & K12 curriculum guardrails,
optionally synthesizes neural Chinese teacher voice via `edge-tts` (with graceful Web Speech fallback),
and outputs a 100% self-contained, Zero-CDN interactive HTML file ready for Antigravity, Codex,
WorkBuddy, Doubao, or any modern desktop/mobile browser.
"""

from __future__ import annotations

import argparse
import copy
import html
import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
ASSETS_DIR = SKILL_ROOT / "assets"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from tts_synthesizer import enrich_lesson_with_tts  # noqa: E402
from validate_lesson import validate_lesson_spec, validate_rendered_html  # noqa: E402


def select_template_path(lesson: Dict[str, Any], template_choice: str = "auto") -> Path:
    if template_choice == "concept":
        return ASSETS_DIR / "concept-lab-template.html"
    if template_choice == "board":
        return ASSETS_DIR / "interactive-board-template.html"
    # Auto selection: use streamlined concept lab only for pure non-canvas concept cards without steps checkpoints
    engine = (lesson.get("visual") or {}).get("engine", "geometry2d")
    if lesson.get("mode") == "concept" and engine == "concept_map" and not (lesson.get("methods") or []):
        return ASSETS_DIR / "concept-lab-template.html"
    return ASSETS_DIR / "interactive-board-template.html"


def build_lesson_html(
    lesson: Dict[str, Any],
    tts_mode: str = "auto",
    template_choice: str = "auto",
    voice_override: Optional[str] = None,
    cache_dir: Optional[Path] = None,
    skip_validate: bool = False,
) -> Tuple[str, Dict[str, Any]]:
    """Build self-contained HTML string and return (html_string, build_report)."""
    lesson_copy = copy.deepcopy(lesson)
    errors, warnings = validate_lesson_spec(lesson_copy)
    if errors and not skip_validate:
        raise ValueError("Lesson 校验失败:\n" + "\n".join(f"- {e}" for e in errors))

    tts_stats = enrich_lesson_with_tts(
        lesson_copy,
        mode=tts_mode,
        voice_override=voice_override,
        cache_dir=cache_dir,
    )

    tpl_path = select_template_path(lesson_copy, template_choice)
    template_text = tpl_path.read_text(encoding="utf-8")

    # Escape `</` inside JSON so embedded <script type="application/json"> can never terminate prematurely
    json_payload = json.dumps(lesson_copy, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page_title = html.escape(f"{lesson_copy.get('title', '智能助学画板')} · 苏格拉底 K12 导师")

    rendered = template_text.replace("__PAGE_TITLE__", page_title).replace("__LESSON_DATA_JSON__", json_payload)

    html_errors, html_warnings = validate_rendered_html(rendered)
    if html_errors:
        raise ValueError("生成的 HTML 未通过安全/CSP 校验:\n" + "\n".join(f"- {e}" for e in html_errors))

    report = {
        "template": tpl_path.name,
        "specWarnings": warnings,
        "htmlWarnings": html_warnings,
        "tts": tts_stats,
        "sizeBytes": len(rendered.encode("utf-8")),
    }
    return rendered, report


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a zero-CDN interactive K12 lesson HTML from lesson.json.")
    parser.add_argument("--spec", type=Path, required=True, help="Path to lesson.json")
    parser.add_argument("--out", type=Path, required=True, help="Output HTML file path")
    parser.add_argument(
        "--tts",
        choices=("auto", "edge", "web", "none"),
        default="auto",
        help="TTS mode: auto (edge-tts if installed else Web Speech), edge, web, none",
    )
    parser.add_argument(
        "--template",
        choices=("auto", "board", "concept"),
        default="auto",
        help="HTML template choice (default: auto)",
    )
    parser.add_argument("--voice", type=str, default=None, help="Override edge-tts voice name")
    parser.add_argument("--cache-dir", type=Path, default=None, help="Optional TTS MP3 cache directory")
    parser.add_argument("--skip-validate", action="store_true", help="Skip strict spec validation")
    args = parser.parse_args()

    lesson_data = json.loads(args.spec.read_text(encoding="utf-8"))
    rendered, report = build_lesson_html(
        lesson_data,
        tts_mode=args.tts,
        template_choice=args.template,
        voice_override=args.voice,
        cache_dir=args.cache_dir,
        skip_validate=args.skip_validate,
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(rendered, encoding="utf-8")

    print(f"[OK] 生成成功: {args.out}")
    print(f"     模板: {report['template']} | 大小: {report['sizeBytes'] / 1024:.1f} KB")
    tts = report["tts"]
    print(
        f"     语音: mode={tts['modeRequested']} voice={tts['voice']} "
        f"embedded={tts['embeddedCount']} web_fallback={tts['fallbackCount']}"
    )
    for w in report["specWarnings"]:
        print(f"     [WARN] {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
