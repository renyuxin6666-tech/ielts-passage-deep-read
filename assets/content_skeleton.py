#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精读页内容骨架 —— 复制到工作区改名 make_<文章>_content.py 后填写。

本骨架同时是一个可直接运行的最小示例：示例短文为仓库自造的中性说明文，
不含任何考试真题原文、答案表或用户数据，可安全用于公开仓库的演示与 CI。

链路（在仓库根目录执行，或把 <repo> 换成克隆后的绝对路径）:
    python assets/content_skeleton.py                       # 生成 assets/demo-content.json
    python <repo>/scripts/build.py demo-content.json -o demo.html
    python <repo>/scripts/check_page.py demo-content.json demo.html

填写要点（详见 references/page-spec.md）:
  * JSON 内的 HTML 属性一律用单引号
  * 词条正文必须是纯文本，禁止出现 HTML 标签（模板用 textContent 渲染）
  * 长难句表第一列必须是文章里一整句的逐字转录，禁止 ... / … / (略) / etc.
  * 考点卡紧跟对应段落，错题卡用 <div class='box warn'> 四要素
  * 表格里其余的 … 只是「待填占位」，交付前必须全部替换
"""
import json
import re
from pathlib import Path

OUT = Path(__file__).with_name("demo-content.json")  # TODO 改成 <文章>-content.json

# ---------------------------------------------------------------- 逐字原文
# 示例文本：仓库自造，用于演示「逐字原文 + 高亮 + 长难句断言」的最小闭环。
RAW = {
    "A": "Across many cities, public libraries have begun to extend their opening hours well into the evening, a change that supporters describe as a quiet but decisive improvement in the daily lives of shift workers and students.",
    "B": "Because the additional hours are financed from a fixed municipal budget, however, every extra evening of service must be weighed against the cost of staffing the building and of keeping its heating and lighting systems running after dark.",
}
CN = {
    "A": "在许多城市，公共图书馆已开始把开放时间延长到深夜；支持者把这一变化形容为对轮班工人与学生日常生活一项安静却决定性的改善。",
    "B": "然而，由于新增时段由固定的市政预算支付，每多开放一个傍晚，都必须与楼内人力配置以及天黑后供暖、照明系统持续运转的成本一并权衡。",
}

PAT = re.compile(r"\b(extend|financed|weighed)\b")
TAG = re.compile(r"<[^>]+>")


def hl(t):
    """只给词表里的词套高亮标签，不改变原文任何一个字符。"""
    return PAT.sub(lambda m: "<b class='w' data-w='" + m.group(1) + "'>" + m.group(1) + "</b>", t)


PARAS = [
    {"pn": k, "pt": pt, "en": hl(RAW[k]), "cn": CN[k]}
    for k, pt in [("A", "延长开放时间"), ("B", "预算约束")]
]
CORPUS = " ".join(TAG.sub("", p["en"]) for p in PARAS)

# ---------------------------------------------------------------- 长难句（完整原句）
# 铁律：S 里每一句都必须是正文里一整句的逐字转录，从首词到句末标点，零省略。
S = {"A": RAW["A"], "B": RAW["B"]}
for k, v in S.items():
    assert v in CORPUS, "长难句不是逐字原句: " + k
    assert not any(x in v for x in ("...", "…", "etc.")), "长难句含省略标记: " + k

SYNTAX_INFO = [
    ("A", "libraries have begun to extend <b>their opening hours</b>",
     "Across many cities 地点状语；a change that 引导的同位语＋定语从句",
     "a change 概括的是前面整件事，不是某一项新服务"),
    ("B", "every extra evening <b>must be weighed against</b> the cost",
     "Because 原因状语从句；however 插入转折；of staffing 与 of keeping 并列",
     "weigh A against B 是权衡，不是称重；成本有 staffing 与 keeping 两项"),
]
SYNTAX_ROWS = "\n".join(
    "<tr><td>" + S[k] + "（" + k + "）</td><td>" + bone + "</td><td>" + dep + "</td><td>" + warn + "</td></tr>"
    for k, bone, dep, warn in SYNTAX_INFO
)

# ---------------------------------------------------------------- meta
meta = {
    "title": "示例短文 · 逐段精读（生词可点 · 考点穿插）",
    "kicker": "DEMO · 自造示例文本 · 逐段精读",
    "h1": "Evening Opening Hours in Public Libraries",
    "sub": "逐段原文 + 逐段直译 · 橙字生词可点（词族／近义词群辨析／反义／搭配／考点） · 考点穿插到对应段落",
    "by": "来源：本仓库自造示例文本（非任何考试真题） | 2 段 | 配套 2 道示例题",
    "chips": ["2 段 / 约 60 词", {"t": "示例题 2 道", "cls": "hot"}],
    "termnote": " · 术语与熟词僻义 3 条 · 近义词群 3 组 · 长难句 2 句",
    "oneline": [
        "第一段：先给出现象（延长开放时间）与受益人群，再给评价。",
        "第二段：用预算约束把话题从「该不该做」转成「代价怎么算」。",
    ],
    "figure": "",
    "footer": """<b>阅读说明</b> · 原文来源：本仓库自造的演示短文，<b>不含任何考试真题原文、答案表或用户数据</b>；使用本 skill 时请自行提供有使用权的文本。<br>
    英文段落为逐字原文，中文为逐段直译；<b>「考点穿插」「词汇网络」「长难句」「核查」「批判性阅读」「自测」各节都是整理者所加，不属于原文</b>。<br>
    音标按常见标注给出，<b>未逐词联网核验</b>；词条中的近义词辨析、反义与搭配为整理者所加，考试拼写以试题文本为准。<br>
    成品为单文件，无外链图片、无 CDN，可离线打开；橙色高亮词点击后弹出含词族、近义词群、反义与考点的详细卡片。""",
}

# ---------------------------------------------------------------- sections
sections = [
    {
        "id": "s1", "no": "01", "h2": "速览：这次的题目与你的作答", "enh": "At a glance",
        "lead": "先钉住作答事实：<b>答对 X 题、答错 Y 题、Z 题空白</b>。空白不扣分但就是 0 分。",
        "paras": [],
        "html": """<div class='kpi'>
<div class='k'><div class='v'>2</div><div class='l'>自然段</div></div>
<div class='k s'><div class='v'>X</div><div class='l'>答对（绿）</div></div>
<div class='k b'><div class='v'>Y</div><div class='l'>答错（红）+ Z 空白</div></div>
</div>
<div class='tblwrap'><table class='tbl'>
<caption>表 1 · 答题卡逐题判读与错因归类（… 为待填占位）</caption>
<thead><tr><th>题号</th><th>状态</th><th>正确答案</th><th>错因类型（仅错题）</th></tr></thead>
<tbody>
<tr><td>…</td><td class='ok'>绿 · 对</td><td>…</td><td>—</td></tr>
<tr class='hl'><td>…</td><td class='no'>红 · 错</td><td>…</td><td>定位错 / 语义错 / 判断逻辑错</td></tr>
</tbody></table></div>""",
    },
    {
        "id": "s2", "no": "02", "h2": "逐段原文与直译 · 考点穿插", "enh": "Text & points",
        "lead": "英文为逐字原文，中文为直译；<b>每段之后的考点卡属于整理者判断</b>。",
        "paras": PARAS,
        "html": """<div class='box idea'><h4>本段覆盖的考点</h4>
<ul><li><b>Q1</b>：题干 <i>quiet but decisive improvement</i> ↔ 原文 <i>a quiet but decisive improvement</i>；同义替换链 improvement / benefit / gain。</li>
<li><b>Q2</b>：题干 <i>fixed budget</i> ↔ 原文 <i>financed from a fixed municipal budget</i>；注意 weighed against 是权衡而非否定。</li></ul></div>

<div class='box warn'><h4>Q__ · 判断逻辑错（错题卡模板）</h4>
<ul>
<li><b>错因类型</b>：把「权衡成本」读成「反对延长」。</li>
<li><b>原文硬依据</b>：<i>Because the additional hours are financed from a fixed municipal budget, however, every extra evening of service must be weighed against the cost of staffing the building and of keeping its heating and lighting systems running after dark.</i></li>
<li><b>正确判定</b>：作者只要求把收益与成本一并计算，没有下「不该做」的结论，因此是 NOT GIVEN 而不是 NO。</li>
<li><b>下次动作</b>：分列「原文说了什么 / 题干断言什么 / 是否矛盾」三行再判。</li>
</ul></div>""",
    },
    {
        "id": "s3", "no": "03", "h2": "长难句拆解：完整原句", "enh": "Syntax",
        "lead": "先抓主句主谓，再把插入语、分词短语、同位语一层层挂回去。<b>下表第一列均为逐字完整原句，未作任何省略。</b>",
        "paras": [],
        # 硬性规则：第一列每格 = 文章里一整句，从首词到句末标点，去掉标签后与原文完全一致。
        "html": """<div class='tblwrap'><table class='tbl'>
<caption>表 2 · 长句的结构与易错点（原句完整照录）</caption>
<thead><tr><th>原句（段）</th><th>骨架</th><th>挂件</th><th>易错点</th></tr></thead>
<tbody>
""" + SYNTAX_ROWS + """
</tbody></table></div>""",
    },
    {
        "id": "s4", "no": "04", "h2": "详细生词表", "enh": "Vocabulary",
        "lead": "每个词条含文中义、词族构词、近义词群辨析、反义、搭配与对应考点。",
        "paras": [],
        # 必须有 <tbody id='vocabBody'></tbody>：build.py 靠它自动填充全部词条。
        # 手写 <tr> 会触发「有 vocab 但页面里找不到 vocabBody」的内容校验失败。
        "html": """<div class='tblwrap'><table class='tbl' id='vocabTable'>
<caption>表 3 · 生词一览（正文橙字可点击展开详情；本表由脚本自动填充）</caption>
<thead><tr><th>生词</th><th>音标</th><th>词性</th><th>文中义</th><th>词族 / 近义词群辨析 / 反义 / 搭配 / 考点</th></tr></thead>
<tbody id='vocabBody'></tbody>
</table></div>""",
    },
    {
        "id": "s5", "no": "05", "h2": "近义词群矩阵", "enh": "Word families",
        "lead": "把易混词放进同一语义场比较，差别比单个释义更重要。",
        "paras": [],
        "html": """<div class='tblwrap'><table class='tbl'>
<thead><tr><th>语义场</th><th>核心词</th><th>近义同类</th><th>细微差别</th><th>反义</th><th>考点</th></tr></thead>
<tbody><tr><td>扩大</td><td>extend</td><td>expand / prolong / lengthen</td><td>extend 常接时间或范围，expand 偏体积与规模</td><td>shorten / reduce</td><td>Q1 的 opening hours 搭配</td></tr></tbody>
</table></div>""",
    },
    {
        "id": "s6", "no": "06", "h2": "术语与熟词僻义", "enh": "Idioms",
        "lead": "字面都认识、合起来容易读错的表达。",
        "paras": [],
        "html": """<div class='tblwrap'><table class='tbl'>
<thead><tr><th>表达</th><th>文中义</th><th>提示</th></tr></thead>
<tbody><tr><td>weigh A against B</td><td>把 A 与 B 放在一起权衡</td><td>不是称重，也没有「否定 A」的意思</td></tr></tbody></table></div>""",
    },
    {
        "id": "s7", "no": "07", "h2": "数字、版本与史实核查", "enh": "Fact check",
        "lead": "所有数字自己复算一遍；文本与史实冲突时，<b>做题一律以文本为准</b>。",
        "paras": [],
        "html": """<div class='tblwrap'><table class='tbl'>
<thead><tr><th>核查项</th><th>文本</th><th>复算 / 史实</th><th>结论</th></tr></thead>
<tbody><tr><td>示例性质</td><td>本仓库自造文本</td><td>无外部来源，不涉及真题</td><td>所有「事实」只在文内成立</td></tr></tbody></table></div>""",
    },
    {
        "id": "s8", "no": "08", "h2": "批判性阅读", "enh": "Critical reading",
        "lead": "这些问题不考记忆，考的是「作者到底有没有这么说」。",
        "paras": [],
        "html": """<details class='q'><summary>① 作者是否反对延长开放时间？</summary><div class='a'>没有。第二段只要求权衡成本，未给出反对结论。</div></details>""",
    },
    {
        "id": "s9", "no": "09", "h2": "自测（含误答反驳）", "enh": "Self test",
        "lead": "先自己答，再展开；每题答案里都给一段「常见误答反驳」。",
        "paras": [],
        "html": """<details class='q'><summary>① weighed against 说明作者持什么态度？</summary>
<div class='a'>答案：只提出需要权衡。<b>常见误答</b>：把它读成「反对」。反驳：原文没有出现 oppose、should not 一类评价词。</div></details>""",
    },
    {
        "id": "s10", "no": "10", "h2": "答案速查", "enh": "Answer key",
        "lead": "一页打印版。",
        "paras": [],
        "html": """<div class='tblwrap'><table class='tbl'>
<thead><tr><th>题号</th><th>答案</th><th>定位段</th><th>同义替换</th></tr></thead>
<tbody><tr><td>Q1</td><td>示例答案</td><td>A</td><td>improvement ↔ benefit</td></tr></tbody></table></div>""",
    },
]

# ---------------------------------------------------------------- vocab
# 结构: [音标, 词性, 中文简义, 详细词条纯文本]
# 六要素：文中义 / 词族与构词 / 近义词群（含细微差别）/ 反义 / 搭配 / 考点
vocab = {
    "extend": [
        "/ɪkˈstend/", "v.", "延长；扩大",
        "文中义：把图书馆的开放时间延长到傍晚。｜"
        "词族与构词：ex-（向外）+ tend（伸展）；extension n. 延长、扩建部分 / extensive adj. 广泛的 / extent n. 程度。｜"
        "近义词群：expand 扩大规模、prolong 拖长时间、lengthen 加长、stretch 拉长；"
        "差别在 extend 兼可用于时间与范围，expand 多指体积或业务规模，prolong 常带「拖得过久」的负面色彩。｜"
        "同类词辨析：extent 是名词「程度」，不是 extend 的过去式；extended 与 extensive 一个表「被延长的」，一个表「范围广的」。｜"
        "反义：shorten / reduce / curtail。｜"
        "搭配：extend opening hours / extend a deadline / extend an invitation。｜"
        "考点：Q1 里 open longer 与 extend opening hours 的替换链；填空时先判动词原形再取词。",
    ],
    "financed": [
        "/ˈfaɪnænst/", "v. pp.", "为……提供资金",
        "文中义：新增时段由一份固定的市政预算支付。｜"
        "词族与构词：finance n./v. 财政、资助 / financial adj. 财务的 / financing n. 融资 / financially adv.。｜"
        "近义词群：fund 资助、sponsor 赞助、subsidise 补贴、underwrite 承保或包销；"
        "差别在 finance 中性指资金来源，fund 常指专项拨款，subsidise 隐含补差额。｜"
        "同类词辨析：financial 与 fiscal 都译「财政的」，fiscal 更偏政府税收与年度。｜"
        "反义：unfunded / self-funded（非严格反义，属资金来源对立）。｜"
        "搭配：be financed from a budget / publicly financed / finance a project。｜"
        "考点：Q2 里 paid for 与 financed from 的替换；注意被动语态后接 from 引出资金来源。",
    ],
    "weighed": [
        "/weɪd/", "v. pp.", "权衡；掂量",
        "文中义：把多开放一晚的收益与人力、供暖照明成本放在一起比较。｜"
        "词族与构词：weigh v. 称重、权衡 / weight n. 重量 / weighty adj. 重大的 / overweight adj. 超重的。｜"
        "近义词群：balance 平衡比较、consider 考虑、evaluate 评估、compare 对比；"
        "差别在 weigh A against B 固定表达「就 A 与 B 作取舍」，balance 强调两端相等，evaluate 只评估一侧。｜"
        "同类词辨析：way（道路）与 weigh（称重）同音或近音，别混；weighted 常指统计加权。｜"
        "反义：ignore / disregard。｜"
        "搭配：weigh A against B / weigh the pros and cons / weigh the evidence。｜"
        "考点：Q2 的判断边界，作者只说要权衡，没有下反对结论，不能判成 NO。",
    ],
}

# ---------------------------------------------------------------- 收尾处理
# 1) 词条必须是纯文本：模板用 textContent 渲染，混入 HTML 标签会显示成字面 <b>
for _v in vocab.values():
    _v[3] = TAG.sub("", _v[3])

# 2) 长词条会撑爆弹卡，注入 CSS 补丁（放在最后一节末尾即可全局生效）
CSS_PATCH = """<style>
#vcard{max-height:min(74vh,600px);overflow:auto}
#vocabTable td:last-child{min-width:340px}
.tblwrap{overflow-x:auto}
</style>"""
sections[-1]["html"] += "\n" + CSS_PATCH

data = {"meta": meta, "sections": sections, "vocab": vocab}
OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"written: {OUT}  ({OUT.stat().st_size:,} bytes)")
