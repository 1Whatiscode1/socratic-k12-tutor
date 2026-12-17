# OpenAI Codex 专属适配指南

`skills/socratic-k12-tutor` 已内置标准的 `SKILL.md` 与 `agents/openai.yaml` 扩展配置，开箱兼容 OpenAI Codex CLI 与桌面端。

## 安装方式

```powershell
# Windows PowerShell
.\installers\install.ps1 -Target codex -Scope user -InstallTTS
```

```bash
# macOS / Linux
bash ./installers/install.sh --target codex --scope user --install-tts
```

手动安装路径：
- 全局路径：`~/.codex/skills/socratic-k12-tutor/`
- 项目路径：`.codex/skills/socratic-k12-tutor/`

## Codex 使用体验
1. 在对话中直接发题目或问知识点（例如：“帮我辅导一下这道高中椭圆动点题，不要直接给答案”）。
2. Codex 会自动按 `SKILL.md` 完成学段判定与防剧透引导，并调用 `scripts/build_interactive_lesson.py` 在工作区生成单文件交互画板 `.html`（附带本地拟真语音讲解或浏览器语音）。
3. 双击生成的 `.html` 文件或在终端用默认浏览器打开即可拖动圆锥曲线动点、点击听语音讲解并完成步步解锁！
