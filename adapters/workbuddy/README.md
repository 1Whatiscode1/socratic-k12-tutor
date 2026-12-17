# 腾讯 WorkBuddy / CodeBuddy 专属适配指南

本 Skill 完全兼容腾讯 **WorkBuddy** 与 **CodeBuddy** 技能规范。

## 安装方式

```powershell
# Windows PowerShell（同时安装到 WorkBuddy 与 CodeBuddy）
.\installers\install.ps1 -Target workbuddy -Scope user -InstallTTS
```

```bash
# macOS / Linux
bash ./installers/install.sh --target workbuddy --scope user --install-tts
```

手动安装路径：
- WorkBuddy 用户级：`~/.workbuddy/skills/socratic-k12-tutor/`
- WorkBuddy 项目级：`.workbuddy/skills/socratic-k12-tutor/`
- CodeBuddy 项目级：`.codebuddy/skills/socratic-k12-tutor/`

## 安全与规范保障
- 所有脚本均位于 `scripts/` 下，纯标准库 Python（仅 `edge-tts` 为可选语音依赖），**无混淆代码、无静默外部下载、无高危系统命令、无 `eval`/`new Function`**，完全透明可审计，确保友好通过企业级安全检测。
- 支持 `${CODEBUDDY_SKILL_DIR}` 环境变量路径解析。
