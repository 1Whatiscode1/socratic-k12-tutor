# Google Antigravity 专属适配指南

本仓库根目录自带 `plugin.json`，同时遵循 `.agents/skills/<name>/SKILL.md` 规范，原生适配 Google Antigravity！

## 安装方式

### 方式一：一键脚本安装（推荐）
```powershell
# Windows PowerShell（安装到 Antigravity 全局配置）
.\installers\install.ps1 -Target antigravity -Scope user

# 如果希望启用 AI 拟真中文老师语音（免费 Microsoft 神经网络语音），加上 -InstallTTS
.\installers\install.ps1 -Target antigravity -Scope user -InstallTTS
```

```bash
# macOS / Linux
bash ./installers/install.sh --target antigravity --scope user --install-tts
```

### 方式二：作为项目级 Skill 使用
直接把 `skills/socratic-k12-tutor` 复制到你的项目 `.agents/skills/socratic-k12-tutor` 下即可被 Antigravity 自动按需发现。

## Antigravity 专属特性利用
- **零外部 CDN 与无 `eval` 的严格 CSP 合规**：交互画板不引用任何外链 JS/CSS，且内置纯递归下降数学表达式解析器（无 `new Function`/`eval`），在 Antigravity 内置沙箱 iframe 中 100% 稳定运行。
- **自动深浅色主题同步**：通过 `--ui-*` 作用域变量无缝继承 Antigravity 注入的 `--background`/`--card`/`--foreground`/`--primary` 语义令牌，不覆写 `:root`，并监听 `themechange` 实时重绘 Canvas。
- **独立侧边栏 Artifact 交互体验**：类 GeoGebra 动态画板以独立 HTML Artifact 打开，获得宽敞的动点拖动、缩放、轨迹与分步语音讲解空间。
- **拟真音频绕过 iframe 语音限制**：启用 `edge-tts` 后，构建器会将老师讲解语音直接编码为 Base64 MP3 内嵌进 `<audio>`，点击按钮 100% 清晰发声。
