# 组件与字段速查

## 一、JSON 字段表

```jsonc
{
  "meta": {
    "title":     "浏览器标签标题",
    "kicker":    "顶部小字：期刊 卷 (年) 页 · 逐段精读",
    "h1":        "论文英文原题（可含 <br>）",
    "sub":       "副标题：一句话说清这篇在干什么",
    "by":        "作者行，可含 <br> 与 &nbsp;|&nbsp;",
    "chips":     ["纯文字标签", {"t":"重点","cls":"hot"}, {"t":"问题","cls":"bad"}],
    "termnote":  " · 术语 18 条",            // 可选，跟在「生词 N 个」后面
    "oneline":   ["第一段（可用 <b>）", "第二段"],   // 可选，「一句话」金色区块
    "figure":    "<div class='mapbox'>…</div>",   // 可选，结构示意图
    "footer":    "阅读说明 HTML"                  // 必填
  },
  "sections": [
    {
      "id":   "s1",                  // 只能字母开头
      "no":   "01",                  // 可选，缺省按序号补零
      "h2":   "节标题",
      "enh":  "At a glance",         // 可选，标题后的斜体英文
      "lead": "导语，可用 <b>",        // 可选
      "paras": [                     // 逐段中英对照，自动生成 <article class="p">
        {"pn":"Abstract","pt":"原文首段","en":"…","cn":"…"}
      ],
      "html": "<div class='box warn'>…</div>"   // 可选，自由 HTML 追加在本节末尾
    }
  ],
  "vocab": {
    "word": ["/ipa/", "n.", "中文", "用法 / 记忆提示"]
  }
}
```

## 二、写 JSON 里的 HTML：属性一律用单引号

这是最容易出错的地方。JSON 字符串用双引号定界，所以内部的 HTML 属性如果用双引号就得写 `\"`，一处漏转义整个文件报废。

**规则：`html`、`figure`、`footer`、`lead`、`oneline` 里所有 HTML 属性值用单引号。**

```json
"html": "<div class='box warn'><h4>数字复核</h4><ul><li>…</li></ul></div>"
```

生词标注同理（脚本对单双引号都认）：

```json
"en": "… suffers from data <b class='w' data-w='manipulation'>manipulation</b> and …"
```

## 三、可复制片段

### KPI 数字卡

```html
<div class='kpi'>
  <div class='k'><div class='v'>0.93</div><div class='l'>mAP@0.5（平面图）</div></div>
  <div class='k s'><div class='v'>179 B</div><div class='l'>单笔交易</div></div>
  <div class='k b'><div class='v'>12.5 KB</div><div class='l'>被高估的收益</div></div>
</div>
```

`class='k'` 橙色数字 / `'k s'` 绿色（好事）/ `'k b'` 红色（可疑）。

### 判断 box

```html
<div class='box idea'><h4>值得抄的</h4>
  <ul><li>…</li></ul>
</div>

<div class='box warn'><h4>要警惕的</h4>
  <p>…</p>
</div>
```

`idea` 绿底 = 正面结论；`warn` 红底 = 问题与风险。**只放判断，不放原文。**

### 数据表

```html
<div class='tblwrap'>
  <table class='tbl'>
    <caption>表 2 · 三种数据配置的对比</caption>
    <thead><tr><th>配置</th><th>mAP@0.5</th><th>说明</th></tr></thead>
    <tbody>
      <tr><td>original</td><td class='num'>0.507</td><td>整图</td></tr>
      <tr class='hl'><td>tiled + SAHI</td><td class='num'>0.934</td><td>最优</td></tr>
    </tbody>
  </table>
</div>
```

`td class='num'` 右对齐等宽数字；`tr class='hl'` 整行淡黄高亮；单元格内 `<span class='ok'>`/`<span class='no'>` 表示对/错。

### 折叠问答（批判性阅读）

```html
<details class='q'><summary>分母是什么？报了吗？</summary>
  <div class='a'>没报。<b>没有分母的指标不能用于比较。</b></div>
</details>
```

### 原文插图

在 `section.html` 里写占位符，构建时替换成 `<figure>`：

```json
"html": "  <div class='box idea'><h4>…</h4></div>\n\n<!--FIG:9-->"
```

```bash
python "<skill>/scripts/build.py" content.json -o out.html --figs figs/embed.json
```

渲染结果（自动，无需手写）：

```html
<figure class="fig" id="fig9">
<img src="data:image/jpeg;base64,…" alt="Fig. 9 · Illustration of the developed blockchain transaction data model.">
<figcaption><span class="fn">Fig. 9</span>Illustration of the developed blockchain transaction data model.
<span class="src">原文 p.9 · 点击放大</span></figcaption>
</figure>
```

要点：

- 图注取自 `embed.json`，是原文的 `Fig. N.` 整句，**不要改写**——读者要能对上原页。
- 图号在正文里引用过才放图；正文完全没提的图，放在相关段落后面并补一句「这张图说明什么」。
- 同一锚点放多张时按编号顺序写，连续图的间距由 CSS 控制，不会挤在一起。
- 点击图任意位置全屏放大，Esc 或点击关闭。这是唯一的查看细节的方法，因为正文里图宽只有约 900 px。
- 打印时自动隐藏灯箱、避免图片跨页断开。

### 结构示意图（简化重绘）

**只在需要「先建立骨架」时用**，且必须标「不是原图，原图见 Fig. N」。原图永远优先。

```html
<div class='mapbox'>
<svg viewBox='0 0 680 200' role='img' xmlns='http://www.w3.org/2000/svg'>
<title>三阶段流程</title>
<desc>输入经中间步骤到输出</desc>
<defs>
<marker id='ar' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='6' markerHeight='6' orient='auto-start-reverse'>
<path d='M2 1L8 5L2 9' fill='none' stroke='context-stroke' stroke-width='1.5'/>
</marker>
</defs>
<rect x='16' y='40' width='180' height='58' rx='7' fill='#fff' stroke='#e6dfd3'/>
<text x='106' y='74' text-anchor='middle' font-family='Microsoft YaHei,sans-serif' font-size='13' font-weight='700' fill='#191c20'>输入</text>
<path d='M200 69 L456 69' fill='none' stroke='#b8611a' stroke-width='1.4' marker-end='url(#ar)'/>
</svg>
<div class='cap'>图 0 · 阅读导引：按原文 §3.1 的文字描述重绘的简化结构，<b>不是原图</b>——原图见 Fig. 6。</div>
</div>
```

配色：纸质白 `#fff`/`#e6dfd3`、强调橙 `#b8611a`、正面绿 `#0e6b52`+`#edf7f2`、可疑红 `#a12a2a`。
文字必须与底色对比：浅底深字。**每个 `<text>` 都要显式写 `fill`，否则继承黑色、暗色底上不可读。**

### 术语表

```html
<div class='tblwrap'>
  <table class='tbl'>
    <thead><tr><th>术语</th><th>中文</th><th>说明</th></tr></thead>
    <tbody>
      <tr><td>CID</td><td>内容标识符</td><td>文件内容的 256 bit 哈希，既是地址也是完整性证明</td></tr>
    </tbody>
  </table>
</div>
```

### 生词表容器（固定在最后一节，id 不可改）

```html
<div class='tblwrap'>
  <table class='tbl' id='vocabTable'>
    <thead><tr><th>生词</th><th>音标</th><th>词性</th><th>中文</th><th>用法 / 记忆</th></tr></thead>
    <tbody id='vocabBody'></tbody>
  </table>
</div>
```

`<tbody id='vocabBody'>` 由脚本注入，**留空**。缺了它脚本会直接报错。

## 四、样式类清单

| 类 | 用于 |
|---|---|
| `box idea` / `box warn` | 绿/红判断框 |
| `kpi` `.k` `.k.s` `.k.b` | 数字卡 |
| `tblwrap` > `tbl` | 表格外框（移动端可横向滚动） |
| `td.vw` / `td.vi` | 生词列 / 音标列（自动由脚本渲染） |
| `details.q` | 折叠问答 |
| `mapbox` + `.cap` | 示意图与图注 |
| `b.w` + `data-w` | 生词高亮 |
| `hl` | 表格行高亮 |
| `ok` / `no` | 表格单元格对/错 |

新增样式请改 `assets/template.html`，不要在内容 JSON 里写 `<style>`——内联样式会破坏打印和暗色适配。
