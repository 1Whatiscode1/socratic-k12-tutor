# 数理化深度交互可视化指南与 `lesson.json` 规范（STEM Visual Guide）

> 本指南规定如何为 **数学、物理、化学** 题目与知识点设计**零外部 CDN、可拖动探索、防剧透分步解锁、带混合语音讲解**的交互画板。

---

## 一、核心设计铁律

1. **零外部 CDN**：所有生成 HTML 必须完全自包含（纯原生 HTML5 Canvas / SVG / CSS / JS），不依赖 GeoGebra/JSXGraph/MathJax/KaTeX 外部脚本，确保在 Antigravity 严格 CSP、WorkBuddy 桌面端、离线校园网和本地浏览器 100% 流畅运行。
2. **防剧透可见性（`visibleFromStep`）**：
   - `Step 0` 探索画面中**严禁**出现最终答案数值、核心辅助线或推导结论；
   - 所有辅助线、切线、阴影面积、垂线、关键公式标注必须绑定 `visibleFromStep >= 1`（或特定 `methodId`），随学生推进步骤动态浮现。
3. **真交互、非静态图**：
   - 凡是题目里存在**动点、变化参数、滑片、可调条件**，必须提供可拖动点（点吸附在圆锥曲线/线段/函数上）或实时参数滑块，并配备**实时度量面板**（让学生拖动时亲眼看见不变量、极值点、临界状态）。
4. **口语化语音讲稿（`narration`）**：
   - 每一步都要写一段**自然口语化、像真老师面对面讲话**的 `narration` 文本（不要把 LaTeX 源码如 `\frac{x^2}{a^2}` 原封不动塞进朗读文本！要写成自然中文口语，例如“a 平方分之 x 平方加 b 平方分之 y 平方等于 1”或“线段 P F 1 加上 P F 2 的长度”）。

---

## 二、五大内置交互引擎选择指南

在 `lesson.json` 的 `visual.engine` 字段中按学科与题型选择：

| 引擎名 (`visual.engine`) | 适用学科与场景 | 内置交互能力 |
| :--- | :--- | :--- |
| `geometry2d` | **初高中数学**：圆锥曲线（椭圆/双曲线/抛物线）、函数图像、动点最值、几何辅助线、圆与直线、解三角形 | 类 GeoGebra 2D 坐标系（缩放/平移/网格）、自由动点与**曲线约束动点**（鼠标/触摸拖动）、焦点/准线/渐近线、实时度量（距离/角度/斜率/面积/周长）、轨迹留痕（Trace）、参数滑块、按步骤与解法动态显隐辅助线 |
| `elementary_manipulative` | **小学数学（1–6年级）**：鸡兔同笼、线段图（和差倍/追及相遇）、分数面积块 | 亲切卡通风格（无复杂坐标系）、实物卡片互动、滑块逐只替换动画、动态小车/人物行程条、分数切分块 |
| `physics_sim` | **初高中物理**：滑动变阻器动态电路、力学斜面受力分解、运动学图像、凸透镜成像 | 拖动滑片实时改变电阻与电表指针/电流动画、调节斜面倾角看重力的两个分力实时变化、移动蜡烛看凸透镜光路与实像/虚像变化 |
| `chemistry_lab` | **初高中化学**：可逆反应速率与化学平衡、粒子碰撞模拟、酸碱中和/原子结构 | 分子运动粒子缸、调节浓度/温度/压强看正向/逆向速率曲线实时突变与重新平衡、动态状态指示 |
| `concept_map` | **全科知识点与文科**：概念关系网、语文阅读结构、英语时态时间轴、历史因果链、生物流程 | 可点击聚焦的节点图谱、分步展开讲解、正反易错辨析卡片、自测微挑战 |

---

## 三、`lesson.json` 完整 Schema 规范

```json
{
  "schemaVersion": "1.0",
  "id": "unique-lesson-slug",
  "title": "椭圆上的动点与焦点三角形面积最值",
  "mode": "problem",
  "subject": "数学",
  "grade": {
    "code": "high_11_12",
    "label": "高中二年级（选择性必修）",
    "guardrailNote": "严禁使用洛必达或大学微积分；解答题需用椭圆定义与几何性质规范推导"
  },
  "problem": {
    "statement": "已知椭圆 $\\frac{x^2}{25} + \\frac{y^2}{16} = 1$ 的左右焦点分别为 $F_1, F_2$，点 $P$ 是椭圆上的动点。探索 $\\triangle PF_1F_2$ 的周长变化规律，并求其面积的最大值。",
    "given": [
      "椭圆方程 $\\frac{x^2}{25} + \\frac{y^2}{16} = 1$（即 $a=5, b=4$）",
      "$F_1, F_2$ 为左右焦点，点 $P$ 在椭圆上任意运动"
    ],
    "goal": "发现周长规律，并求出 $\\triangle PF_1F_2$ 面积的最大值"
  },
  "voice": {
    "preferredVoice": "zh-CN-XiaoxiaoNeural",
    "rate": "+0%",
    "introNarration": "你好呀！先别着急动笔算，试着用鼠标拖动椭圆上的橙色动点 P，边拖边观察右边仪表盘里的数字变化，看看你能发现什么秘密？"
  },
  "visual": {
    "engine": "geometry2d",
    "config": { "...引擎专属配置，见第四节..." }
  },
  "steps": [
    {
      "id": "step-0",
      "phase": "explore",
      "title": "动手探索：拖动点 P 观察不变量",
      "prompt": "沿着椭圆拖动点 P 一整圈，看看 |PF₁| + |PF₂| 和面积 S 分别是怎么变化的？",
      "hint": "仔细看实时度量区里的两条焦半径之和，再看看点 P 移到最上方或最下方时三角形高发生了什么变化。",
      "checkpoint": {
        "question": "拖动一圈后，你观察到 |PF₁| + |PF₂| 的值怎么样？",
        "options": [
          { "label": "一直在变化，点越靠右越大", "correct": false, "feedback": "再慢一点拖动点 P 看看右边读数哦，左边的变长时右边刚好在变短呢！" },
          { "label": "始终保持为 10（也就是 2a）不变", "correct": true, "feedback": "眼睛真尖！这就是椭圆最核心的第一定义：到两焦点距离之和恒等于 2a！" }
        ]
      },
      "narration": "欢迎来到探索画板！先别急着看答案，试着按住椭圆上的橙色动点 P 慢慢拖动一圈。留心观察两个量：第一，P F 1 加 P F 2 的总和变不变？第二，三角形的面积在点 P 走到哪个位置时变得最大？",
      "revealText": "通过动手观察我们发现：无论点 $P$ 在哪里，$|PF_1|+|PF_2| = 10$ 始终不变；而三角形的高随着 $P$ 的上下移动而变化。"
    }
  ],
  "methods": [
    {
      "id": "intuitive",
      "tag": "最易理解法",
      "badgeColor": "emerald",
      "title": "底 × 高 ÷ 2 直接观察法",
      "summary": "以焦距 $|F_1F_2|=2c$ 为固定底边，把面积最大值转化为求高 $|y_P|$ 的最大值。",
      "pros": "最直观、零复杂计算、一眼看透几何本质",
      "caution": "记得验证点 $P$ 不能在 $x$ 轴上（否则三点共线构不成三角形）",
      "bestFor": "所有求焦点三角形面积最值的基础题与选择填空",
      "steps": [
        "由 $a^2=25, b^2=16$ 得 $c=\\sqrt{a^2-b^2}=3$，故底边 $|F_1F_2|=2c=6$ 固定不变。",
        "$\\triangle PF_1F_2$ 的面积 $S = \\frac{1}{2} \\cdot |F_1F_2| \\cdot |y_P| = 3|y_P|$。",
        "点 $P$ 在椭圆上，故 $|y_P| \\le b = 4$，当且仅当 $P$ 在短轴端点 $(0, \\pm 4)$ 时取等号。",
        "因此最大面积 $S_{\\max} = 3 \\times 4 = 12$，周长恒为 $2a + 2c = 16$。"
      ],
      "narration": "先看最易理解的方法：把 F 1 F 2 当作固定不变的底边，长度是 2 c 等于 6。三角形的面积就是二分之一乘底乘高，高就是点 P 纵坐标的绝对值。因为点 P 在椭圆上，最高只能跑到短轴端点，纵坐标最大是 b 等于 4，所以最大面积直接就是 3 乘 4 等于 12！"
    },
    {
      "id": "optimal",
      "tag": "考场最优解",
      "badgeColor": "indigo",
      "title": "焦半径公式 + 几何极值通法",
      "summary": "结合 $S = b^2 \\tan\\frac{\\theta}{2}$ 与顶角 $\\theta = \\angle F_1PF_2$ 在短轴端点处取最大值的几何性质，一题通吃“张角最值 + 面积最值”双考法。",
      "pros": "一旦遇到附带角度限制或求 $\\angle F_1PF_2$ 最大值时，可一步秒杀",
      "caution": "解答题若用 $S=b^2\\tan\\frac{\\theta}{2}$ 需先用余弦定理与定义两行推证，不可直接甩结论",
      "bestFor": "高考综合题同时考察焦点三角形张角、离心率范围与面积",
      "steps": [
        {
          "title": "写推论：建立 S 与张角 θ 的公式",
          "text": "由定义 $|PF_1|+|PF_2|=2a$ 及余弦定理推得 $S = b^2\\tan\\frac{\\theta}{2}$。",
          "narration": "第一步，把椭圆第一定义和余弦定理连起来，可以推出焦点三角形面积等于 b 平方乘以二分之西塔的正切。",
          "canvasCaption": "聚焦顶角 θ = ∠F₁PF₂ 与切线几何结构",
          "showElements": ["poly_PF1F2", "ang_P"],
          "highlightElements": ["ang_P"],
          "focusPoint": { "id": "P", "theta": 0.85 }
        },
        {
          "title": "找极值：P 到短轴端点时张角与面积同时最大",
          "text": "当 $P$ 移至短轴端点 $(0,\\pm 4)$ 时，$|PF_1|=|PF_2|=a$，张角 $\\theta$ 最大，故 $S_{\\max} = bc = 12$。",
          "narration": "第二步，拖动点 P 到短轴端点，此时两边对称相等，张角达到最大，面积也同时达到最大值 b 乘 c 等于 12。",
          "canvasCaption": "动点 P 移至短轴端点 (0, 4)，张角与面积齐达极大",
          "showElements": ["poly_PF1F2", "ang_P", "tan_P"],
          "highlightElements": ["P", "ang_P"],
          "focusPoint": { "id": "P", "theta": 1.5708 }
        }
      ],
      "narration": "再看考场提速的通法：在焦点三角形里，面积等于 b 平方乘以二分之西塔的正切，当点 P 在短轴端点时，张角和面积同时达到最大，最大面积就是 b 乘 c 等于 12。"
    }
  ],
  "takeaway": {
    "mantra": "椭圆动点看定义（和为 $2a$），焦点三角算面积（底定 $2c$ 高看 $b$，短轴端点齐最值）。",
    "pitfalls": [
      "误把 $a^2=25$ 当作 $a=25$，或算 $c$ 时写成 $\\sqrt{a^2+b^2}$（椭圆是减号，双曲线才是加号！）",
      "漏掉点 $P$ 不能在长轴端点 $( \\pm 5, 0 )$ 处（此时构不成三角形，$S > 0$）"
    ],
    "variantQuiz": {
      "question": "【举一反三】若椭圆改为 $\\frac{x^2}{169} + \\frac{y^2}{25} = 1$，则焦点三角形 $\\triangle PF_1F_2$ 面积的最大值是多少？",
      "options": [
        { "label": "60", "correct": true, "feedback": "完全正确！$a=13, b=5 \\Rightarrow c=\\sqrt{169-25}=12$，最大面积 $S_{\\max}=bc=5\\times 12=60$！" },
        { "label": "65", "correct": false, "feedback": "小心别把 $a=13$ 当成 $c$ 啦！记得先算 $c=\\sqrt{a^2-b^2}=12$，再用 $bc$。" },
        { "label": "120", "correct": false, "feedback": "算三角形面积别忘了除以 2 哦：$\\frac{1}{2} \\times 2c \\times b = bc = 60$。" }
      ]
    }
  }
}
```

---

## 四、各引擎 `visual.config` 核心配置说明

### 1. `geometry2d`（类 GeoGebra 2D 动态几何与圆锥曲线）
支持字段：
- `viewBox`: `{ "xMin": -7, "xMax": 7, "yMin": -5.5, "yMax": 5.5 }`
- `showGrid`: `true` / `false`, `showAxes`: `true` / `false`
- `sliders`: 数组，每项 `{ "id": "a", "label": "半长轴 a", "min": 3, "max": 7, "step": 0.1, "value": 5 }`
- `curves`: 支持：
  - `{ "id": "E", "type": "ellipse", "cx": 0, "cy": 0, "a": "a", "b": "b", "color": "#2563eb", "label": "椭圆 E" }`
  - `{ "id": "H", "type": "hyperbola", "cx": 0, "cy": 0, "a": 3, "b": 4, "axis": "x" }`
  - `{ "id": "P", "type": "parabola", "p": 2, "axis": "x" }`（$y^2=2px$）
  - `{ "id": "C", "type": "circle", "cx": 0, "cy": 0, "r": 4 }`
  - `{ "id": "F", "type": "function", "expr": "0.5*x*x - 2", "color": "#2563eb" }`
- `points`: 支持静态点、自由拖动点、**曲线约束拖动点**、计算点：
  - 静态/计算焦点：`{ "id": "F1", "type": "computed", "xExpr": "-Math.sqrt(Math.max(0.01, a*a - b*b))", "yExpr": "0", "label": "F₁", "color": "#dc2626" }`
  - 椭圆上可拖动动点：`{ "id": "P", "type": "on_ellipse", "a": "a", "b": "b", "theta": 0.95, "label": "P (拖动我)", "color": "#f97316", "draggable": true, "trace": false }`
  - 抛物线上动点：`type: "on_parabola"`, 双曲线上动点：`type: "on_hyperbola"`, 圆上动点：`type: "on_circle"`, 函数曲线上动点：`type: "on_function"`, 自由点：`type: "free"`
  - 垂足/中点：`type: "foot_x"`（向 $x$ 轴作垂足）或 `type: "midpoint"`（两点中点，支持 `trace: true` 展示中点轨迹！）
- `elements`: 几何连线、多边形、切线、辅助线（**均支持 `visibleFromStep` 和 `methodIds` 实现防剧透！**）：
  - `segment`, `dashed_segment`, `line`, `tangent_ellipse`, `polygon`, `right_angle`, `angle_arc`, `label`
- `measurements`: 实时仪表盘卡片（`expr` 支持安全数学表达式，自动读取所有点坐标 `P.x, P.y`、距离 helper `dist(P, F1)`、滑块值 `a, b` 等），同样支持 `visibleFromStep`！

### 2. `elementary_manipulative`（小学数形结合学具）
- `scene`: `"chicken_rabbit"` | `"bar_model"` | `"fraction_blocks"`
- `chicken_rabbit` 参数：`totalHeads`, `totalLegs`, `initialRabbits`（默认 0，即先假设全是鸡！让学生拖动滑块/点按钮一只一只把鸡变成兔子，直观看到每换 1 只总脚数就 $+2$，绝不用方程！）

### 3. `physics_sim`（中学物理动态仿真）
- `scene`: `"dc_circuit"` | `"inclined_plane"` | `"convex_lens"`
- `dc_circuit` 参数：`voltage` ($U$), `rFixed` ($R_1$), `rSliderMax` ($R_2$ 最大阻值), `sliderRatio` (0~1，学生直接在画布上拖动滑片 $P$!), `mode` (`"series"` | `"parallel"`), `showCurrentDots`: `true`

### 4. `chemistry_lab`（中学化学动态微观与速率实验室）
- `scene`: `"equilibrium"`（可逆反应微观粒子容器 + 实时 $v_{\text{正}} / v_{\text{逆}}$ 速率-时间曲线 + 改变浓度/温度/压强按钮，一键扰动平衡观察移动方向！）

### 5. `concept_map`（全科交互概念图谱）
- `nodes`: `[{ "id", "label", "group", "summary", "detail", "example", "visibleFromStep", "x", "y" }]`
- `edges`: `[{ "from", "to", "label" }]`

---

## 五、多解法分步画板演示字段（`v1.1` · 强烈推荐）

为了让「最易理解法」「考场最优解」「稳健通法」**每一种都能像主流程一样在画板上分步演示**，`methods[*].steps` 推荐写成对象数组：
- `title`：简短步骤名（如 `作高转化面积`）
- `text`：本步精简说明（支持 `$...$` 数学公式）
- `narration`：自然口语老师讲稿（不含原始 `\frac` 等代码）
- `canvasCaption`：画板顶部同步横幅提示语
- `showElements` / `highlightElements`（`geometry2d`）：本步要展示/高亮发光的元素或点 `id` 数组
- `focusPoint`（`geometry2d`）：自动平滑移动动点到关键几何位置，例如 `{ "id": "P", "theta": 1.5708 }`
- `simState`（学具/物理/化学引擎）：
  - `elementary_manipulative`：`{ "rabbits": 5 }` / `{ "guessUnit": 12 }`
  - `physics_sim`：`{ "sliderRatio": 0.85, "highlightComponent": "V1" }`（支持 `"R1"|"R2"|"A"|"V1"|"V2"|"U"`）
  - `chemistry_lab`：`{ "action": "temp_up" }`（支持 `"reset"|"conc_up"|"temp_up"|"pressure_up"|"catalyst"`）

