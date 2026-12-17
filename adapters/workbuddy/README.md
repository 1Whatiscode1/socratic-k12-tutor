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

## 如何更新已安装的 Skill
原来装在 WorkBuddy 里的旧版本仍可正常使用，但本地 Skill 是静态文件夹，代码升级后需要同步覆盖一次：

```powershell
# 在仓库根目录运行一键更新脚本（自动拉取 GitHub 最新版并同步所有已安装的 Agent）
.\installers\update.ps1
```
更新完成后，在 WorkBuddy 中**新开一个对话窗口**即可生效。也可以直接在 WorkBuddy 对话里对它说：
> 请从 `https://github.com/1Whatiscode1/socratic-k12-tutor` 拉取最新版本并更新我本地的 `~/.workbuddy/skills/socratic-k12-tutor`。
