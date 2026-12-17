# 主流 Agent 平台特性检测与适配指南（Platform Adapters）

本 Skill 遵循开放 `Agent Skills (SKILL.md)` 标准，同一套核心内核可无缝运行于主流 Agent，并根据不同宿主平台的独有能力自动发挥最佳体验。

---

## 一、平台能力矩阵与最佳策略

| 宿主平台 | 发现/安装路径 | 本地脚本执行 | 最佳可视化交付方式 | 语音讲解引擎 |
| :--- | :--- | :--- | :--- | :--- |
| **Google Antigravity** | `.agents/skills/` 或 `~/.gemini/config/skills/` 或 Plugin (`plugin.json`) | 支持 | **原生 Generative UI**：运行 `build_interactive_lesson.py` 生成零 CDN HTML 后，通过原生写文件工具保存为 Artifact（轻交互短卡 $\le 450\text{px}$ 可 `<agent-embed>` 内嵌；类 GeoGebra 复杂交互画板用独立侧边栏 Artifact 以获得完整拖动体验），自动同步宿主深浅色主题变量 | 优先 `edge-tts` Base64 内嵌 MP3（绕过沙箱 Web Speech 限制），自动降级 Web Speech + 同步字幕 |
| **OpenAI Codex** | `.codex/skills/` 或 `~/.codex/skills/`（含 `agents/openai.yaml`） | 支持 | 调用 `scripts/build_interactive_lesson.py` 在工作区生成单文件 `.html`，输出明确路径与本地预览命令（或直接打开默认浏览器） | 优先 `edge-tts` 内嵌音频，无该包时自动降级浏览器 Web Speech API |
| **腾讯 WorkBuddy / CodeBuddy** | `.workbuddy/skills/`、`~/.workbuddy/skills/` 或 `.codebuddy/skills/` | 支持（支持 `${CODEBUDDY_SKILL_DIR}`） | 调用 `${CODEBUDDY_SKILL_DIR}/scripts/build_interactive_lesson.py` 生成单文件 HTML，直接在内置预览或浏览器中展示；所有脚本透明、无隐蔽网络下载或高危系统命令，友好通过平台安全扫描 | 混合双引擎（`edge-tts` 优先 + 浏览器 Web Speech 降级） |
| **豆包工作 / 扣子 / 飞书工作伙伴** | Skill 目录或 `adapters/doubao/SYSTEM_PROMPT.md` | 视模式而定（工作台支持 / 对话端无 Shell） | 有脚本环境时走标准构建器；纯对话/无 Shell 环境时直接输出单文件零 CDN HTML 代码块（或可预览 HTML 卡片）供学生一键运行，不支持预览时优雅降级为 Mermaid/ASCII 图 + 分步文字交互 | 有脚本走 `edge-tts`；无脚本自动使用 HTML 内置 Web Speech API + 同步卡拉 OK 字幕 |
| **Claude Code / Cursor / Trae / OpenCode** | `.claude/skills/`、`.cursor/skills/`、`.agents/skills/` | 支持 | 调用 `scripts/build_interactive_lesson.py` 生成单文件 HTML 并提示打开预览 | 混合双引擎（`edge-tts` 优先 + Web Speech 降级） |

---

## 二、Antigravity 专属适配细节

当检测到当前运行在 **Antigravity** 环境时，务必遵守以下最佳实践：

1. **严格零外部 CDN**：`interactive-board-template.html` 与 `concept-lab-template.html` 均已做成 100% 零外部依赖，绝不引入任何外链 JS/CSS/字体。
2. **原生主题变量兼容（不污染 `:root`）**：
   - 模板通过自定义前缀 `--ui-bg: var(--background, ...)` 继承宿主注入的语义变量（`--background`、`--card`、`--foreground`、`--muted-foreground`、`--border`、`--primary`），且监听 `window.addEventListener('themechange', ...)` 实时重绘 Canvas，不覆写 `:root` 上的系统变量。
3. **Artifact 呈现规则**：
   - 将构建好的最终单文件 HTML 写入 Artifact 目录（使用原生 `write_file` 并附带 `ArtifactMetadata: { UserFacing: true, RequestFeedback: false, ... }`）；
   - **完整交互画板（类 GeoGebra 拖动、多解法对比、语音控制栏）** 需要充足空间，应以**独立侧边栏 Artifact**形式呈现，并在对话中给出 clickable 链接 + 第 1 步苏格拉底引导问题。
4. **音频可靠性保障**：
   - 在嵌套 iframe 沙箱中，浏览器原生 `speechSynthesis` 有时会受浏览器策略限制；因此在 Antigravity 环境下**强烈推荐优先用 `build_interactive_lesson.py --tts auto`** 检测 `edge-tts` 生成 Base64 MP3 内嵌 `<audio>`，确保点击播放按钮 100% 发出清晰自然的中文老师语音；若未安装 `edge-tts`，前端会自动无缝降级为 Web Speech API + 逐句高亮同步字幕，并在界面提示 `pip install edge-tts` 可升级拟真语音。

---

## 三、脚本路径解析策略（跨平台防找不到文件）

不同平台下 Skill 目录所在位置不同，调用脚本前按以下顺序解析脚本路径：
1. 若存在环境变量 `CODEBUDDY_SKILL_DIR` 或 `CLAUDE_SKILL_DIR`：使用 `$SKILL_DIR/scripts/...`；
2. 否则按相对路径定位当前 `SKILL.md` 所在目录的 `scripts/` 子目录；
3. 若处于纯对话/无 Shell 环境：跳过脚本调用，直接按照 `references/stem-visual-guide.md` 与 `assets/` 中的结构生成纯前端自包含 HTML 或渐进对话引导。
