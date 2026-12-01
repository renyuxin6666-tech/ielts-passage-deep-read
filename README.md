# ielts-passage-deep-read

把一篇**带题目的英文阅读文章**（剑桥雅思／其他考试阅读／截图里的文章＋题目）做成两样东西：

1. 聊天里能直接复盘的**逐题精析**：定位原句、同义替换链、逐项排除、错因归类；
2. 一个**单文件、零外链、可离线打开**的精读网页：逐段中英对照、可点击的详细生词卡、逐字完整原句的长难句拆解、考点穿插到对应段落、错题红卡、数字与来源核查、批判性阅读与自测。

它同时是一个可安装的 **Agent Skill**（根目录下的 `SKILL.md` 是入口），也是一组可独立运行的 Python 脚本。`scripts/build.py` 与 `assets/template.html` 已随仓库自带，**不需要安装另一个 skill，也不需要任何第三方 Python 包**。

> 本仓库只提供方法与模板，**不含任何考试真题原文、题目、答案表或用户答题卡截图**。示例短文是仓库自造的中性说明文。

---

## 五条铁律

| # | 规则 |
|---|---|
| 1 | **长难句拆解一律给逐字完整原句。** 表中「原句」列每格必须是文章里一整句，从首词到句末标点，禁止 `…`、`...`、`(略)`、`etc.`、只写首尾、把两句压成一句。允许 `<b>` 高亮结构词与 `<br>` 换行，去标签后须与原文完全一致。 |
| 2 | **生词释义不做简释。** 每词条必须含文中义、词族与构词、近义词群辨析、同类词辨析、反义、搭配、对应考点；另给近义词群矩阵与熟词僻义表。 |
| 3 | **考点穿插进对应段落**，不集中堆在末尾。每道错题配红框四要素卡：错因类型 → 原文硬依据 → 正确判定 → 下次动作。 |
| 4 | **判断与原文分离。** 原文区只放逐字原文，中文区只放直译；整理者所加内容放进独立 box／独立节，并在页脚声明。 |
| 5 | **先核事实，再下结论。** 答题卡逐题号判色；原文与答案至少核对两个独立来源；发现「只做了一篇算不出分数」「截图里其实只有 1 题作答」「网上解析自相矛盾」要直接指出。 |

---

## 目录结构

```
ielts-passage-deep-read/
├── SKILL.md                      # Agent Skill 入口（frontmatter + 工作流）
├── README.md                     # 本文件
├── LICENSE                       # MIT（版权人：renyuxin6666-tech）
├── .gitignore                    # 忽略生成物：它们可能含你粘贴的原文与答案
├── .gitattributes                # 统一 LF 行尾，避免 Windows CRLF 转换
├── assets/
│   ├── content_skeleton.py       # 内容脚本骨架，同时是可直接运行的最小示例
│   └── template.html             # 单文件页面模板（全部 CSS / JS 内联）
├── scripts/
│   ├── build.py                  # JSON → 单文件 HTML，含结构与 JS 语法自检
│   ├── check_page.py             # 成品全项自检（长难句零省略是硬检查）
│   └── smoke_test.py             # 一键跑通：骨架 → 构建 → 自检
├── references/
│   ├── workflow.md               # 截图转录、判色、来源核对、逐题四件套、分数换算
│   ├── page-spec.md              # JSON 字段、各节规格、长难句硬模板
│   ├── components.md             # 渲染器字段与可用组件速查
│   └── troubleshooting.md        # 实测踩过的工程陷阱
└── examples/
    └── demo.md                   # 示例怎么跑、怎么换成你自己的文章
```

`scripts/build.py` 通过 `Path(__file__).parent.parent / assets / template.html` 找模板——**移动文件时请保持 `scripts/` 与 `assets/` 同级**。

---

## 快速开始

**环境**：Python 3.9+。`node` 仅用于可选的 JS 语法检查，缺失时脚本自动跳过；截图裁剪示例用到 `Pillow`，不影响主链路。

```bash
git clone https://github.com/renyuxin6666-tech/ielts-passage-deep-read.git
cd ielts-passage-deep-read
python scripts/smoke_test.py        # 一键验证：生成示例 → 构建 → 全项自检
```

看到 `SMOKE TEST PASS` 说明渲染器与自检脚本在你的环境里可用。手动跑一遍三步链路：

```bash
# 1) 复制骨架到你的工作目录（Windows 用 copy）
cp assets/content_skeleton.py make_my_content.py     # Windows: copy assets\content_skeleton.py make_my_content.py

# 2) 编辑 make_my_content.py：逐字填原文、直译、题目、词条、长难句
python make_my_content.py                            # 生成 my-content.json

# 3) 构建并自检（把 <repo> 换成本仓库路径；在工作目录内执行）
python <repo>/scripts/build.py my-content.json -o my_deep_read.html
python <repo>/scripts/check_page.py my-content.json my_deep_read.html
```

`build.py` 会校验字段完整、section id 唯一、`data-w` 与词表覆盖、标签配平与 JS 语法；`check_page.py` 会逐格检查长难句原句是否含省略号、去标签后是否是正文的逐字子串，以及词条六要素、词表覆盖、`meta.footer`、0 外链。**报错必须修到通过，不要用 `--no-check` 绕过。**

---

## 输入形态与判读边界

| 输入 | 处理 |
|---|---|
| 答题截图 + 「帮我解析这道题」 | 完整走本 skill |
| 「按上一篇那样再来一篇」「我错了 N 个」 | 完整走本 skill，沿用页面规格 |
| 只问一个单词／一个数字／一句翻译 | 直接回答，不生成整页 |
| 学术论文 PDF、判断「值不值得引」 | 不在本仓库范围内 |
| 只问分数换算、不给文章 | 只给换算表 + 前提说明 |

答题卡判色：**红＝错，绿＝对，白／浅底带框＝空白未作答**（空白不算错题，但按到手分就是 0 分）。深灰方块通常表示**未提交／未判色**，不等于答错也不等于空白；局部截图只判可见题，不推测被遮挡的题。

**单篇 N 题不能换算 40 题制 9 分制成绩**。阅读整套是 3 篇 40 题、每题 1 分原始分再换算；A 类与 G 类换算表不同，总分还是听说读写四项平均。`references/workflow.md` 里给的是通用参考锚点，每次考试略有浮动。

---

## 成品页包含什么

速览与作答事实 → 读前必厘清 → 全文结构图 → **逐段原文＋逐段直译＋考点穿插** → 错题专项复盘 → 全题同义替换回扣总表 → **长难句拆解（完整原句）** → 详细生词表 → 近义词群矩阵 → 熟词僻义 → 数字／版本／史实核查 → 批判性阅读 → 带「误答反驳」的自测 → 答案速查。

节数可按文章增删；橙色高亮词点击后弹出词卡。全部 CSS 与 JS 内联，**0 外链、可离线、可直接打印**。

---

## 作为 Agent Skill 安装

把**整个目录**复制到你的 agent 的 skills 目录即可，根目录的 `SKILL.md` 会被识别：

```bash
# WorkBuddy
cp -r ielts-passage-deep-read ~/.workbuddy/skills/

# Claude Code（项目级）
cp -r ielts-passage-deep-read <项目>/.claude/skills/
```

Skill 面向中文提问触发：「帮我解析这篇文章」「精读一下」「生词释义标详细点」「同类词近义词都写上」「长难句拆解」「把考点穿插进去」「我错了 N 个」「按第一篇那样再做一篇」。完整流程与规格见 `SKILL.md` 与 `references/`。

---

## 版权、隐私与使用边界（公开仓库请读完）

1. **仓库内容**：只包含方法、脚本、模板与一段自造示例短文；没有任何剑桥／雅思真题原文、题目、答案表，也没有用户截图或成绩数据。
2. **生成物会包含你粘贴的文本**。`*-content.json` 与 `*_deep_read.html` 默认已被 `.gitignore` 忽略——**不要把它们提交到任何 Git 仓库（尤其是公开仓库）**，也不要把答题卡截图（可能含姓名、账号、平台水印）放进仓库。
3. **LICENSE 只覆盖本仓库的代码与文档**，不覆盖你自己的文章、第三方题库或真题集。若要做公开示例，请使用自有文本或已获授权的材料。
4. **换算表是通用参考值**，不是官方逐次标准；音标未逐词联网核验；词条里的近义词辨析、反义、搭配是整理者所加，不是原文。
5. **文本与史实冲突时，做题一律以试题文本为准**，不把背景知识带进 T/F/NG 或 YES/NO/NOT GIVEN 判定。
6. **本仓库为公开仓库且采用 MIT LICENSE**：版权人 `renyuxin6666-tech`，任何人可依 MIT 条款使用、修改、再分发本仓库的代码与文档。若不想授予这些权限，需删除 `LICENSE` 并把仓库改回 private（无 LICENSE 时 GitHub 默认「保留所有权利」）。

---

## 上传到 GitHub

作为**独立新仓库**：

```bash
cd ielts-passage-deep-read
git init
git add .
git commit -m "Add self-contained IELTS passage deep-read skill"
# 若已安装 GitHub CLI：
gh repo create ielts-passage-deep-read --public --source=. --remote=origin --push
# 没有 gh 时：
git remote add origin https://github.com/renyuxin6666-tech/ielts-passage-deep-read.git
git branch -M main
git push -u origin main
```

推送前自查：

```bash
git status --porcelain          # 确认没有 *-content.json / *_deep_read.html / shot_crops/
git grep -n "$HOME"             # 不应残留任何本机主目录路径（Git Bash / macOS / Linux）
python scripts/smoke_test.py    # 应输出 SMOKE TEST PASS
```

若想放进**已有仓库**当子目录，直接把该目录复制进去提交即可；注意别把生成物一起 `git add .`。

**公开 vs 私有**：本仓库当前为 **public**（2026-12-01 由 private 切换），便于分享；仓库内只有方法、脚本、模板与自造示例。若你打算把含真题原文的内容 JSON 也放进版本管理，请另建 private 仓库，并先确认材料使用权限。

---

## 已知边界 / 排错

- 渲染器只吃结构化 JSON，**不要手写 HTML 骨架**；页面模板的所有占位符由 `build.py` 替换。
- 词条正文用 `textContent` 渲染，**不能含 HTML 标签**；长词条需 CSS 补丁（骨架里已内置）。
- 长难句表的段号请写 `（A）` / `（¶6）` 这类形式，不要写「（段 5）」——自检脚本按前者识别。
- JSON 字符串里的 HTML 属性一律用单引号；高亮词大小写／拼写必须与原文一致。
- 更多实测踩坑（省略号残留、`vocabBody` 必须留空、`data-w` 空格别名、引号收尾完整句等）见 `references/troubleshooting.md`。
- 本 skill 由 20+ 篇剑桥雅思阅读精读实践迭代而来，但**不包含任何一篇的原文或答案**，也不会替你判断某道真题的官方答案。
