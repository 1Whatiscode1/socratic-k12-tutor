# Changelog

All notable changes to **socratic-k12-tutor** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned Roadmap
- **`v1.2.0`**: 新增高中解析几何“双曲线渐近线与抛物线准线焦点弦”预置示例、初中几何“将军饮马与动态翻折”示例、以及可选接入豆包语音/OpenAI TTS 的可扩展语音插件接口。
- **`v1.3.0`**: 新增本地错题本自动归档工具、3D 立体几何旋转视角轻量引擎与化学滴定 pH 曲线交互实验。

---

## [1.1.0] - 2026-12-17

### Added & Improved
- **Visual Clarity & Zero-Confusion Onboarding (`interactive-board-template.html`)**:
  - Added a dismissible **3-step Quick-Start Guide Bar** (`① 左图拖一拖 ➜ ② 右侧闯关听讲解 ➜ ③ 通关后自由看多解法动态演示`) that highlights the student's current phase.
  - Replaced the cluttered multi-card step accordion with a **Single-Focus Active Step Card** + horizontal step pill bar (`第 1 步`, `第 2 步`...) and streamlined floating canvas zoom/reset controls.
  - Streamlined the voice bar into `🔊 听本步讲解` / `▶ 连播` / cycling speed button (`1.0x → 1.25x → 0.85x`) and added a direct unlock link (`已经想通了？直接解锁全部步骤与多种解法 →`).
- **Free-Paced Interactive Canvas Demonstrations for Every Solution Method**:
  - Once unlocked, the UI enters **Free-Pace Mode (`🔓 已全部解锁 · 可自由点击任意解法和步骤调整学习节奏`)** with zero step locks or confirm prompts.
  - Added `normalizeMethodSteps()` supporting rich per-method visual step objects (`title`, `text`, `narration`, `canvasCaption`, `showElements`, `highlightElements`, `focusPoint`, `simState`) with an on-canvas demonstration banner, free step pills (`第 1 步 ... 全图总览`), and **`▶ 自动连播本解法`** (advancing steps & animating the canvas in sync with teacher voice!).
  - Added `applyMethodStep()` visual synchronization across `geometry2d` (smooth point tweening + glowing highlights), `elementary_manipulative`, `physics_sim` (smooth slider tween + pulsing component highlight rings), `chemistry_lab` (live reaction disturbance triggers), and `concept_map`.
- **Scripts, Examples & One-Click Skill Updaters**:
  - Updated `validate_lesson.py` and `tts_synthesizer.py` to validate, guardrail-scan, and synthesize voice for rich dict-based `methods[*].steps`.
  - Upgraded all 4 K12 demos (`examples/01..04`) with per-method interactive canvas step demonstrations and rebuilt `demo.html`.
  - Added `installers/update.ps1` and `installers/update.sh` for one-click updating across WorkBuddy, Antigravity, Codex, CodeBuddy, Claude Code, and Cursor.

---

## [1.0.0] - 2026-12-17

### Added
- **Core Agent Skill (`skills/socratic-k12-tutor/`)**:
  - Added standard `SKILL.md` with progressive-disclosure routing for **Problem-Solving**, **Concept-Mastery**, and **Hybrid Gap-Filling** tracks.
  - Added `agents/openai.yaml` for OpenAI Codex compatibility and root `plugin.json` for Google Antigravity native plugin discovery.
- **K12 Curriculum Guardrails & Pedagogy (`references/`)**:
  - `curriculum-guardrails.md`: Detailed China K12 curriculum whitelists, forbidden higher-grade blacklists (separating Grade 3 vs Grade 4, Primary vs Middle vs High School), and cross-grade ambiguous problem handling.
  - `teaching-protocols.md`: Anti-spoiler 5-stage Socratic problem track, 4-stage concept mastery track, 3-tier hint scaffolding, multi-method rubric (**最易理解法** vs **考场最优解**), error diagnosis taxonomy, and study takeaway closure.
  - `stem-visual-guide.md`, `humanities-guide.md`, and `platform-adapters.md`.
- **Zero-CDN CSP-Safe Interactive Visualization Engine (`assets/`)**:
  - Built `interactive-board-template.html` with 5 interactive engines: `geometry2d` (GeoGebra-like dynamic geometry & conic sections with curve-constrained draggable points, live sliders, traces, tangents, angle arcs, and zoom/pan), `elementary_manipulative` (chicken-rabbit replacement, bar model, fraction blocks), `physics_sim` (interactive DC rheostat circuit, inclined plane forces, convex lens optics), `chemistry_lab` (colliding particles + live $v$-$t$ equilibrium disturbance graph), and `concept_map`.
  - Built `concept-lab-template.html` for streamlined concept exploration.
  - Implemented zero-`eval` recursive-descent math expression parser and inline LaTeX-lite math renderer for 100% CSP compliance across Antigravity, WorkBuddy, and offline browsers.
  - Added anti-spoiler step-locking (`visibleFromStep`), per-method auxiliary visual switching (`methodIds`), dark/light host theme synchronization, and one-click Markdown study note export.
- **Hybrid Dual-Engine Voice System & Deterministic CLI Scripts (`scripts/`)**:
  - `tts_synthesizer.py`: Automatic grade-aware Microsoft neural Chinese teacher voice synthesis via optional `edge-tts` (Base64 MP3 embedded in HTML) with seamless fallback to browser Web Speech API + synchronized karaoke subtitles.
  - `validate_lesson.py`: Automated validation for anti-spoiler compliance, K12 anti-overreach forbidden-term detection, multi-method tags, narration hygiene, and Zero-CDN/CSP HTML checks.
  - `build_interactive_lesson.py`: End-to-end self-contained lesson HTML compiler.
- **Cross-Platform Adapters & One-Click Installers (`adapters/`, `installers/`)**:
  - Added dedicated guides for Google Antigravity, OpenAI Codex, Tencent WorkBuddy/CodeBuddy, and Doubao Work (`SYSTEM_PROMPT.md`).
  - Added `install.ps1` (Windows PowerShell) and `install.sh` (macOS/Linux Bash) installers.
- **Built-in Interactive Demos & Automated Tests (`examples/`, `tests/`)**:
  - Added 4 complete K12 demos (`lesson.json` + compiled `demo.html`): Grade 3 Chicken & Rabbit (no equations!), High School Ellipse Moving Point (GeoGebra-like conic), Middle School Sliding Rheostat Circuit, and High School Chemical Equilibrium Lab.
  - Added 14-case automated regression test suite (`tests/test_skill_suite.py`).
