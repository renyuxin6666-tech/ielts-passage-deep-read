# 精读页规格：JSON 字段、各节要求、长难句硬模板

构建链：`make_<文章>_content.py` → `<文章>-content.json` → 本仓库 `scripts/build.py`（读 `assets/template.html`）→ 单文件 HTML。渲染器与模板已随仓库自带，不依赖其他 skill。字段完整表见本仓库 `references/components.md`，这里只列本 skill 的增量规格。

## 一、JSON 顶层

```jsonc
{
  "meta":   { "title","kicker","h1","sub","by","chips","termnote","oneline","figure","footer" },
  "sections": [ { "id","no","h2","enh","lead","paras":[],"html":"" } ],
  "vocab":  { "word": ["/ipa/", "n.", "中文简义", "详细词条纯文本"] }
}
```

- `meta.footer` **必填**，且必须声明：原文来源与核对方式、英文为原文/中文为直译、哪些节是整理者所加、音标是否逐词核验、成品单文件无外链。
- `sections[].paras[]`：`{"pn":"¶1 或 A","pt":"段落小标题","en":"逐字原文，含 <b class='w' data-w='词'>词</b> 高亮","cn":"逐段直译"}`。
- `vocab` 的键必须与 `data-w` 完全一致；`build.py` 会校验覆盖率。
- JSON 内所有 HTML 属性**用单引号**（`class='box warn'`），避免转义出错。

## 二、逐段原文与考点穿插（核心差异）

段落分组按文章逻辑（如「背景 → 做法 → 结果」「背景装置 → 过程 → 预测/实际 → 两种解释 → 待解」），每组一个 section。每组内：

1. 每个 `paras` 条目 = 一段逐字原文 + 逐段直译；
2. 该段之后紧跟一张**考点卡**（放在 section 的 `html` 里，用 `<div class='box idea'>` 或表格），列出该段覆盖的题号、题干关键词、原文对应说法、同义替换、易错点；
3. 该题若是错题，另加红框卡：

```html
<div class='box warn'>
  <h4>Q15 · 定位错</h4>
  <ul>
    <li><b>错因类型</b>：同型句式误定位（把操作指令当成实验理由）。</li>
    <li><b>原文硬依据</b>：A 段 <i>in the noble cause of education, designed to test whether …</i>（逐字引用）。</li>
    <li><b>正确判定</b>：A 段；B 段只有 <i>as per the rule</i> 的操作指令。</li>
    <li><b>下次动作</b>：先圈题干的 explanation / general / expected 等限定词，再回原文。</li>
  </ul>
</div>
```

## 二·补 生词表容器的硬性要求

`build.py` 靠 ID 找容器自动填充词条，含 `vocab` 的 JSON 必须有一个 section 的 `html` 里带：

```html
<div class='tblwrap'><table class='tbl' id='vocabTable'>
<thead><tr><th>生词</th><th>音标</th><th>词性</th><th>文中义</th><th>词族 / 近义词群辨析 / 反义 / 搭配 / 考点</th></tr></thead>
<tbody id='vocabBody'></tbody>
</table></div>
```

`<tbody id='vocabBody'></tbody>` **必须留空且不能写死 `<tr>`**，否则构建直接报「有 vocab 但页面里找不到 vocabBody」。这是实测踩过的坑，骨架里已正确。

## 三、长难句拆解 · 完整原句硬模板

**这是用户明确指定的规则，最高优先级。**

- 表头固定：`<th>原句（段）</th><th>骨架</th><th>挂件</th><th>易错点</th>`（可加第五列「直译」）。
- **第一列每格 = 文章里一整句的逐字转录**，从首词到句末标点，去掉高亮标签后与原文完全一致。
- 禁止：`…`、`...`、`(略)`、`etc.`、只写首尾、用破折号代替中段、把两句压成一句、把并列成分缩成 `A, B, ... and D`。
- 允许：`<b>` 高亮结构词、`<br>` 换行、句末括号标段落号 `（¶6）` / `（D）`。
- 骨架/挂件/易错点三列可以简写，也可以写语法术语缩写。
- 建议 5–8 句，覆盖全文句法难点，并标出哪些句子直接对应错题。

### 反例（不允许出现在成品里）

```html
<tr><td>There was no standard way … and no agreement as to the best way of bringing some order to the chaos …（¶1）</td>…</tr>
<tr><td>... asked them to predict the average percentage of people ... who would be willing ...（D）</td>…</tr>
<tr><td>The problem ... is to sort out which ... is more plausible. ... This, in essence, is the problem ...（I）</td>…</tr>
```

### 正例

```html
<tr><td>There was no standard way of speaking or writing and no agreement as to the best way of bringing some order to the chaos of English spelling.（¶1）</td><td>There was <b>no A and no B</b></td><td>as to 介词短语；of bringing 动名词后置定语</td><td>as to = about；两个 no 并列不是转折</td></tr>

<tr><td>Prior to carrying out the experiment, Milgram explained his idea to a group of 39 psychiatrists and asked them to predict the average percentage of people in an ordinary population <b>who would be willing</b> to administer the highest shock level of 450 volts.（D）</td><td>Milgram explained … and asked them to predict …</td><td>who 定语从句；of people / in an ordinary population 两层后置定语</td><td>Prior to = before；predict / consensus / anticipated 全表「预期」</td></tr>
```

若一句实在太长导致单元格过宽，用 `<br>` 在从句边界换行，**不删词**：

```html
<tr><td>A few years ago, in one of the most fascinating and disturbing experiments in behavioural psychology,<br>Stanley Milgram of Yale University tested 40 subjects from all walks of life for their willingness to obey instructions given by a 'leader' in a situation <b>in which</b> the subjects might feel a personal distaste for the actions they were called upon to perform.（A）</td>…</tr>
```

自检脚本 `scripts/check_page.py` 会逐格扫描省略号，并把去掉标签后的原句与正文英文原文做逐字比对；不通过就不要交付。

## 四、生词词条规格（不做简释）

`vocab` 第 4 项必须是一段纯文本（**不能含 HTML 标签**，模板用 `textContent` 渲染），六要素齐全，建议平均 300–500 字：

```
文中义：…｜词族与构词：…（同根词、前后缀、词性转换）｜近义词群：A / B / C，差别在 …｜
同类词辨析：…（易混的同类学科称谓、形近词）｜反义：…｜搭配：…｜考点：对应 Q__ 的哪条替换链 / 哪个判断依据
```

自检要求：每个词条都含「近义」「反义」「搭配」「考点」四个标记词。

配套两节：
- **近义词群矩阵**：`<th>语义场</th><th>核心词</th><th>近义同类</th><th>细微差别</th><th>反义</th><th>考点</th>`，8–12 组。例：`obey` 接人/指令、`comply with` 接规则程序、`cooperative` 只是主动配合。
- **熟词僻义表**：20 条以上，三列「表达 / 文中义 / 提示」。

## 五、其余各节

| 节 | 必备内容 |
|---|---|
| 速览 | KPI 卡（段数 / 题数 / 对错空白数）+ 答题卡逐题判读表 + 段落功能与题号映射表 |
| 读前必厘清 | 角色表（原文叫法 → 实际身份 → 相关题）、装置、预测 vs 实际两组数字 |
| 全文结构图 | 内联 SVG（浅底深字），图注必须写「依据原文重绘，不是原文插图」 |
| 全题回扣总表 | 题号 / 答案段落 / 同义替换 / 判定，错题行加 `class='hl'` |
| 错题专项复盘 | 每道错题一张卡 + 两类/三类能力归类 + 与前一篇的联动 |
| 数字/版本/史实核查 | 自己复算一遍（天数、金额换算、百分比分母），列出网络转录本差异并说明是否影响答案 |
| 批判性阅读 | 6–8 问，指出作者是否站队、观点归属、T/F/NG 边界、文本与史实的冲突 |
| 自测 | 5–6 题，每题答案里必须带一段「常见误答反驳」 |
| 答案速查 | 一行式表格，便于打印 |

## 六、CSS 补丁（长词条必加）

把下面这段作为某个 section 的 `html` 末尾注入一次即可：

```html
<style>
#vcard{max-height:min(74vh,600px);overflow:auto}
#vocabTable td:last-child{min-width:340px}
.tblwrap{overflow-x:auto}
</style>
```

## 七、交付前自检清单

- [ ] `build.py` 无 error、无 warning
- [ ] `check_page.py` 全项 PASS，尤其「长难句原句无省略、逐字可在原文找到」
- [ ] 词条 100% 含近义/反义/搭配/考点，且无残留 HTML 标签
- [ ] 原文逐字转录（已与真题电子版核对，版本差异已记录）
- [ ] 考点穿插在对应段落后，错题卡是红框四要素
- [ ] 译文为直译，判断与原文分离，页脚声明了整理者所加内容
- [ ] 成品单文件、0 外链、可离线打开
- [ ] 聊天回复里说清「算得出什么、算不出什么」与遗漏变量
