# 🎓 Socratic K12 Tutor（苏格拉底 K12 智能助学导师）

> **跨平台开源 Agent Skill** —— 专攻中国大陆中小学（K12 全科，数理化深度强化，兼顾大学与竞赛）的苏格拉底式启发教学技能包。  
> **不直接甩答案 · 绝不超纲教学 · 类 GeoGebra 动态拖动 · 点击按钮听拟真老师语音讲解 · 多解法对比（最易理解法 vs 考场最优解）**

![Version](https://img.shields.io/badge/version-v1.1.0-blue)
![Standard](https://img.shields.io/badge/Agent_Skills-SKILL.md-emerald)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ 核心亮点

1. **双轨智能识别与路由**
   - 自动提取学生输入属于 **「题目」**、**「知识点」** 还是 **「做题暴露知识盲区的混合场景」**，分别进入对应的五阶苏格拉底解题流、四步概念建构流或“暂停补课 → 回归解题”流。
2. **严格守住中国大陆 K12 学段防超纲红线**
   - 内置分学段知识白名单与禁区红名单（细化至小学 1–2 / 3 / 4 / 5 / 6 年级、初一 / 初二 / 初三、高一 / 高二三、大学/竞赛）。
   - **绝不用四年级方法教三年级，绝不用方程教小学低中年级，绝不用高中向量/导数教初中生，绝不用大学洛必达秒杀高中解答题**；遇到跨学段歧义题（如鸡兔同笼）主动确认年级，并配自动化校验脚本拦截超纲内容。
3. **防剧透阶梯引导（循序渐进，绝不首轮给答案）**
   - 交互画板默认锁定在 **Step 0 探索态**：先让学生拖动动点、拨动滑块、观察实时度量建立直觉，**隐藏辅助线与结论**；每完成一次思考检验或点击解锁，画板再动态呈现对应辅助线、公式提示与单步语音讲解。
4. **零外部 CDN 的类 GeoGebra 交互可视化引擎**
   - 内置五大自包含 HTML5 Canvas 教学引擎（零外链、无 `eval`/`new Function`、离线与严格 CSP 沙箱 100% 稳定运行）：
     - `geometry2d`：**类 GeoGebra 动态几何与圆锥曲线**（椭圆/双曲线/抛物线/圆/函数、焦点、切线、**吸附在曲线上的可拖动动点**、轨迹留痕 Trace、参数滑块、实时度量、缩放平移）；
     - `elementary_manipulative`：**小学数形结合交互学具**（鸡兔同笼逐只替换、和差倍线段图、分数直观切分）；
     - `physics_sim`：**中学物理动态仿真**（直接拖动电路图上的滑动变阻器滑片 $P$ + 动态电流/电表指针、斜面受力分解、凸透镜光路成像）；
     - `chemistry_lab`：**中学化学微观与平衡实验室**（密闭容器分子碰撞 + 实时 $v_{\text{正}}/v_{\text{逆}}$ 速率-时间图像扰动实验）；
     - `concept_map`：**全科/文科交互概念图谱**（语文结构、英语时态/长难句、历史因果链、地理要素网、生物流程）。
5. **点击即播的混合双引擎语音讲解**
   - **引擎 1（首选）**：检测到 Python 安装 `edge-tts` 后，自动按学生学段匹配免费微软神经网络中文老师音色（小学用活泼温柔的 `XiaoyiNeural`，初高中用清晰沉稳的 `XiaoxiaoNeural` / `YunxiNeural`），Base64 MP3 内嵌进单文件 HTML，在任何沙箱 iframe 均可一键清晰播放；
   - **引擎 2（零依赖自动降级）**：未安装 `edge-tts` 或离线环境自动切换浏览器原生 `Web Speech API` + 逐句高亮同步字幕，支持 `0.85x / 1.0x / 1.25x` 倍速与单步/连播切换。
6. **多解法分步动态演示与自由节奏学习（v1.1 新增）**
   - 引导讲懂（或点击「直接解锁全部」）后立即进入**自由节奏模式**：不再强制加锁，学生可随时点击任意解法和任意步骤，或点击「▶ 自动连播本解法」让语音讲解与画板辅助线/动点/滑片同步演示！
   - 明确标注 **🌱 最易理解法** 与 **⚡ 考场最优解**（及稳健通法），优劣对比表可按需展开/收起；最后提供「一句话口诀 + 易错避坑 + 举一反三变式小测 + 一键复制 Markdown 复盘笔记」。

---

## 🤖 主流 Agent 平台适配矩阵

| 平台 | 适配方式 | 特性增强 | 安装文档 |
| :--- | :--- | :--- | :--- |
| **Google Antigravity** | 原生 `plugin.json` + `.agents/skills/` / `~/.gemini/config/skills/` | 严格零 CDN & 无 `eval` CSP 合规、自适应宿主深浅色主题变量、独立侧边栏 Artifact 宽屏互动、内嵌音频绕过 iframe 静音限制 | [adapters/antigravity/README.md](./adapters/antigravity/README.md) |
| **OpenAI Codex** | 标准 `SKILL.md` + `agents/openai.yaml` | 本地脚本自动校验、合成语音并生成可打开的单文件 HTML 交互画板 | [adapters/codex/README.md](./adapters/codex/README.md) |
| **腾讯 WorkBuddy / CodeBuddy** | `.workbuddy/skills/` & `.codebuddy/skills/` | 支持 `${CODEBUDDY_SKILL_DIR}` 路径解析；纯标准库透明脚本，零高危命令，友好通过安全审计 | [adapters/workbuddy/README.md](./adapters/workbuddy/README.md) |
| **豆包工作 / 扣子 / 飞书工作伙伴** | 标准 `SKILL.md` 或无文件系统便携提示词包 | 自动降级为纯前端零依赖 HTML + 浏览器 Web Speech 语音或分步图文引导 | [adapters/doubao/SYSTEM_PROMPT.md](./adapters/doubao/SYSTEM_PROMPT.md) |
| **Claude Code / Cursor / Trae** | 标准 `.claude/skills/`、`.cursor/skills/`、`.agents/skills/` | 一键安装脚本全自动同步 | 见下方一键安装 |

---

## 🚀 快速安装

### 1. 一键安装到本机主流 Agent

**Windows（PowerShell）：**
```powershell
# 安装到所有支持的 Agent（Antigravity / Codex / WorkBuddy / CodeBuddy / Claude / Cursor）
.\installers\install.ps1 -Target all -Scope user

# 按需指定平台，并顺便安装免费神经网络老师语音依赖（edge-tts）
.\installers\install.ps1 -Target antigravity,codex,workbuddy -Scope user -InstallTTS
```

**macOS / Linux（Bash）：**
```bash
bash ./installers/install.sh --target all --scope user --install-tts
```

### 2. 无文件系统对话端（如豆包网页端 / 扣子 Bot）
直接复制 [adapters/doubao/SYSTEM_PROMPT.md](./adapters/doubao/SYSTEM_PROMPT.md) 中的指令配置到智能体系统提示词即可。

### 3. 如何更新已安装的 Skill（WorkBuddy / 多平台一键升级）
本地已安装的 Skill 仍可继续使用；当仓库发布新版本后，在仓库根目录运行一行更新脚本即可自动拉取并覆盖更新本机所有已安装的客户端：

```powershell
# Windows PowerShell（自动 git pull 并同步更新 WorkBuddy / Antigravity / Codex 等）
.\installers\update.ps1
```

```bash
# macOS / Linux
bash ./installers/update.sh
```
> 更新完成后，在 WorkBuddy / Agent 中**新开一个对话窗口**即刻生效。

### 4. 可选：单独安装免费拟真中文老师语音（`edge-tts`）
```bash
pip install -r skills/socratic-k12-tutor/scripts/requirements-tts.txt
```
> 未安装时完全不影响使用——构建器会自动降级为浏览器自带 Web Speech API + 逐句同步字幕。

---

## 🎮 内置 4 个零依赖交互示例（双击 HTML 即可体验！）

| 示例 | 学段与学科 | 模式与引擎 | 体验亮点 | 文件 |
| :--- | :--- | :--- | :--- | :--- |
| **01 鸡兔同笼** | 小学三年级 · 数学 | 题目 · `elementary_manipulative` | **严禁方程！** 点击按钮把小鸡一只只换成小兔，实时看脚数进度条；对比画图替换法 vs 算术假设法 | [lesson.json](./examples/01-primary3-chicken-rabbit/lesson.json) · [demo.html](./examples/01-primary3-chicken-rabbit/demo.html) |
| **02 椭圆动点最值** | 高中二年级 · 数学 | 题目 · `geometry2d`（类 GeoGebra） | **拖动椭圆上动点 $P$**、调滑块改变 $a,b$、实时看 $|PF_1|+|PF_2|=2a$、分步解锁高与中点紫色轨迹、3 种解法对比 | [lesson.json](./examples/02-highschool-ellipse-moving-point/lesson.json) · [demo.html](./examples/02-highschool-ellipse-moving-point/demo.html) |
| **03 滑动变阻器动态电路** | 初中九年级 · 物理 | 题目 · `physics_sim` | **直接在电路图上拖动滑片 $P$**，看电流粒子快慢与 $A/V_1/V_2$ 表针同步摆动，避开 $U_2=IR_2$ 经典坑 | [lesson.json](./examples/03-middleschool-physics-circuit/lesson.json) · [demo.html](./examples/03-middleschool-physics-circuit/demo.html) |
| **04 化学平衡移动实验室** | 高中二年级 · 化学 | 知识点 · `chemistry_lab` | 微观密闭容器分子碰撞 + 实时 $v$-$t$ 速率曲线；一键升温/加压/加浓/加催化剂，秒懂断点与催化剂真相 | [lesson.json](./examples/04-chemistry-equilibrium-lab/lesson.json) · [demo.html](./examples/04-chemistry-equilibrium-lab/demo.html) |

---

## 🛠️ 命令行工具与自测

```bash
# 1. 校验课程 JSON 是否符合防剧透与防超纲红线
python skills/socratic-k12-tutor/scripts/validate_lesson.py --spec examples/02-highschool-ellipse-moving-point/lesson.json

# 2. 构建单文件零 CDN 交互画板 HTML（--tts auto 自动优先 edge-tts 拟真语音，无包则自动降级 Web Speech）
python skills/socratic-k12-tutor/scripts/build_interactive_lesson.py \
  --spec examples/02-highschool-ellipse-moving-point/lesson.json \
  --out output/ellipse.html \
  --tts auto

# 3. 运行全套自动化测试（结构/防超纲/防剧透/CSP安全/JS语法/数学解析器/安装器）
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 📁 仓库结构

```text
socratic-k12-tutor/
├── plugin.json                              # Antigravity / 通用插件清单
├── README.md                                # 项目说明
├── CHANGELOG.md                             # 语义化版本变更记录
├── skills/
│   └── socratic-k12-tutor/                  # ★ 标准跨平台 Agent Skill 核心（Single Source of Truth）
│       ├── SKILL.md                         # 精简核心路由与教学 SOP
│       ├── agents/openai.yaml               # OpenAI Codex 专属配置
│       ├── references/                      # 按需加载深度知识库
│       │   ├── curriculum-guardrails.md     # 中国大陆 K12 学段课标红线与禁区
│       │   ├── teaching-protocols.md        # 双轨苏格拉底教学与多解法规范
│       │   ├── stem-visual-guide.md         # 数理化交互引擎与 lesson.json Schema
│       │   ├── humanities-guide.md          # 语英史地政生教学与图谱指南
│       │   └── platform-adapters.md         # 各主流 Agent 特性适配指南
│       ├── assets/
│       │   ├── interactive-board-template.html  # 零 CDN 五引擎交互画板模板
│       │   └── concept-lab-template.html        # 轻量知识点概念卡片模板
│       └── scripts/
│           ├── build_interactive_lesson.py  # 单文件交互课件构建器
│           ├── tts_synthesizer.py           # 混合双引擎语音合成模块
│           ├── validate_lesson.py           # 防剧透/防超纲/CSP 合规校验器
│           └── requirements-tts.txt         # 可选 edge-tts 依赖
├── adapters/                                # Antigravity / Codex / WorkBuddy / 豆包工作 适配说明
├── installers/                              # Windows (PowerShell) & macOS/Linux (Bash) 一键安装脚本
├── examples/                                # 4 个覆盖小/初/高数理化的完整交互演示
└── tests/                                   # 自动化回归测试套件
```

---

## 📌 版本管理与迭代规划

本项目严格遵循 [Semantic Versioning](https://semver.org/) 与 [Keep a Changelog](https://keepachangelog.com/) 规范，所有历史版本与后续升级计划记录在 [CHANGELOG.md](./CHANGELOG.md) 中，并同步打 Git Tag（如 `v1.0.0`）。

## 📄 开源协议

基于 [MIT License](./LICENSE) 开源，欢迎老师、家长、学生与 AI 开发者一起提交 Issue / PR 共同完善更多学科仿真场景！
