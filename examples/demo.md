# 最小可运行示例

`assets/content_skeleton.py` 既是**内容脚本骨架**，也是一个**能直接跑通的最小示例**：

- 2 段自造英文短文（公共图书馆延长夜间开放 / 预算约束），配逐段直译；
- 3 个橙字可点词条，六要素齐全；
- 2 句**逐字完整**长难句，骨架里用 `assert v in CORPUS` 保证它们确实来自原文；
- 10 个节：速览、逐段＋考点穿插、长难句、生词表、近义词群、熟词僻义、核查、批判性阅读、自测、答案速查。

示例文本是仓库自造的中性说明文，**不是任何考试真题**，不含原文、题目或答案表，可安全用于公开仓库与 CI。

## 一键验证

在仓库根目录：

```bash
python scripts/smoke_test.py
```

它会在系统临时目录里把骨架复制成 `make_demo_content.py`，依次跑内容生成、`build.py`、`check_page.py`，最后检查 0 外链与占位符是否替换干净。看到 `SMOKE TEST PASS` 即可。**不会往仓库里写任何文件。**

## 手动跑一遍（想看成品 HTML 时）

```bash
python assets/content_skeleton.py                       # 生成 assets/demo-content.json
python scripts/build.py assets/demo-content.json -o demo.html
python scripts/check_page.py assets/demo-content.json demo.html
# 打开 demo.html
```

`demo-content.json` 与 `demo.html` 已被 `.gitignore` 忽略。

## 换成你自己的文章

1. 把骨架复制到工作目录并改名 `make_<文章>_content.py`。
2. 按 `references/page-spec.md` 填 `meta`（`footer` 必填，声明来源与整理者所加内容）。
3. 把 `RAW` / `CN` 换成**逐字原文**与直译；高亮词用 `<b class='w' data-w='词'>词</b>`，键与 `vocab` 完全一致。
4. 长难句表第一列从 `S` 取，保持整句逐字；段号写 `（A）`／`（¶6）`，不要写「（段 5）」。
5. 每段之后紧跟考点卡；错题用 `<div class='box warn'>` 四要素。词条第 4 项保持纯文本，含「近义／反义／搭配／考点」。
6. 把表格里所有 `…` 占位替换掉，再跑三条命令与自检；`RESULT: PASS` 才交付。

## 使用边界

- 你填进去的文章原文、题目、答案表会出现在 `*-content.json` 与 `*_deep_read.html` 里。**这两个生成物默认被忽略，不要提交到任何 Git 仓库（尤其是公开仓库）**；只有你确认拥有使用权的文本才适合做公开示例。
- 答题卡截图可能含姓名、账号、平台水印，也不要放进仓库。
- 本示例里的分数、题号、答案都是演示占位，没有对应任何真实试题。
