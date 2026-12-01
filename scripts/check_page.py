#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精读成品自检：长难句完整原句、词条规格、单文件性。

用法:
    python check_page.py <content.json> [page.html] [--syntax-only]

--syntax-only 只跑长难句完整原句与单文件性检查，用于核验历史页面
（旧版精读页的词条是简释规格，不符合本 skill 的详细词条铁律）。
新生成的页面一律跑全项检查，不允许用这个参数绕过。

检查项:
  1. 长难句表第一列（原句）不得出现 ... / … / (略) / etc. 等省略标记
  2. 原句去标签后必须是正文英文原文的逐字子串（防止改写、截断、拼句）
  3. 每个生词词条含 近义/反义/搭配/考点，且不含 HTML 标签
  4. 词表键与正文 data-w 覆盖关系
  5. HTML 单文件（0 外链）、常见标签配平、meta.footer 存在

任何 FAIL 返回退出码 1，不应交付。
"""
import json
import re
import sys
from html import unescape
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TAG = re.compile(r"<[^>]+>")
ELLIPSIS = re.compile(r"(\.\.\.|…|\(略\)|（略）|&hellip;|&#8230;|\betc\.)", re.I)
PARA_MARK = re.compile(r"[（(]\s*(?:¶\s*)?[0-9A-I]{1,3}\s*[）)]\s*$")
SENT_END = re.compile(r"[.?!]['\"”’]?$")
TR_ROW = re.compile(r"<tr[^>]*>\s*<td[^>]*>(.*?)</td>", re.S | re.I)
DATA_W = re.compile(r"data-w=['\"]([^'\"]+)['\"]")
HTML_IN_TEXT = re.compile(r"</?[A-Za-z][^>]*>")


def norm(s: str) -> str:
    s = unescape(s)
    s = re.sub(r"<br\s*/?>", " ", s, flags=re.I)
    s = TAG.sub("", s)
    s = s.replace("\u00a0", " ").replace("\u2019", "'").replace("\u2018", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", s).strip()


def collect_original(j):
    parts = []
    for sec in j.get("sections", []):
        for p in sec.get("paras", []) or []:
            en = p.get("en", "")
            if en:
                parts.append(norm(en))
    return " ".join(parts)


def main():
    if len(sys.argv) < 2:
        print("usage: check_page.py <content.json> [page.html]")
        return 2
    syntax_only = "--syntax-only" in sys.argv
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    cj = Path(argv[0])
    hp = Path(argv[1]) if len(argv) > 1 else None
    fails, warns = [], []
    if syntax_only:
        print("[MODE] --syntax-only：仅核验长难句与单文件性（历史页面用）")

    if not cj.exists():
        print(f"[FAIL] content json not found: {cj}")
        return 1
    j = json.loads(cj.read_text(encoding="utf-8"))

    # --- 1/2 长难句完整原句 ---
    corpus = collect_original(j)
    syntax_secs = [s for s in j.get("sections", []) if "长难句" in (s.get("h2") or "")]
    if not syntax_secs:
        warns.append("No syntax section found (h2 containing 长难句); skipped full-sentence checks")
    checked = 0
    for sec in syntax_secs:
        cells = TR_ROW.findall(sec.get("html", "") or "")
        if not cells:
            fails.append(f"section '{sec.get('h2')}': no <tr><td> rows parsed")
            continue
        for i, cell in enumerate(cells, 1):
            checked += 1
            label = norm(cell)[:58]
            if ELLIPSIS.search(unescape(cell)):
                fails.append(f"[省略] syntax row {i}: {label} ...")
                continue
            sent = PARA_MARK.sub("", norm(cell)).strip()
            if not SENT_END.search(sent):
                fails.append(f"[非完整句] syntax row {i}: {label}")
            if sent and sent not in corpus:
                fails.append(f"[非原文逐字] syntax row {i}: {label}")
    print(f"[{'PASS' if checked else 'WARN'}] 长难句原句逐格检查：{checked} 行"
          + ("" if not [f for f in fails if 'syntax' in f or '省略' in f or '逐字' in f or '完整句' in f]
             else "（见下方 FAIL）"))

    # --- 3 词条规格（历史页面可跳过） ---
    vocab = j.get("vocab", {}) or {}
    if syntax_only:
        print(f"[SKIP] 词条规格：{len(vocab)} 词（--syntax-only）")
    else:
        missing, dirty = [], []
        for w, v in vocab.items():
            note = v[3] if isinstance(v, (list, tuple)) and len(v) > 3 else ""
            for key in ("近义", "反义", "搭配", "考点"):
                if key not in note:
                    missing.append(f"{w}:{key}")
            if HTML_IN_TEXT.search(note):
                dirty.append(w)
        print(f"[{'PASS' if not missing and not dirty else 'FAIL'}] 词条规格：{len(vocab)} 词，"
              f"缺要素 {len(missing)}，含 HTML 标签 {len(dirty)}")
        if missing:
            fails.append("词条缺要素: " + ", ".join(missing[:12]))
        if dirty:
            fails.append("词条含 HTML 标签: " + ", ".join(dirty[:12]))

    # --- 4 词表覆盖 / 5 meta ---
    all_en = " ".join(
        (p.get("en") or "") for s in j.get("sections", []) for p in (s.get("paras") or [])
    )
    used = set(DATA_W.findall(all_en))
    keys = set(vocab.keys())
    uncovered = used - keys
    unused = keys - used
    print(f"[{'PASS' if not uncovered else 'FAIL'}] 词表覆盖：正文高亮 {len(used)} / 词表 {len(keys)}，"
          f"未收录 {len(uncovered)}，未被引用 {len(unused)}")
    if uncovered:
        fails.append("data-w 未收录: " + ", ".join(sorted(uncovered)[:12]))
    if unused:
        warns.append("词表未被引用: " + ", ".join(sorted(unused)[:12]))

    if not (j.get("meta", {}) or {}).get("footer"):
        fails.append("meta.footer 缺失（必须声明来源、译文性质与整理者所加内容）")
    print(f"[{'PASS' if (j.get('meta', {}) or {}).get('footer') else 'FAIL'}] meta.footer 存在")

    if hp:
        if not hp.exists():
            fails.append(f"HTML not found: {hp}")
        else:
            d = hp.read_text(encoding="utf-8")
            ext = re.findall(r"(?:src|href)\s*=\s*['\"]https?://", d, re.I)
            print(f"[{'PASS' if not ext else 'FAIL'}] 单文件性：外链 {len(ext)}，体积 {hp.stat().st_size:,} B")
            if ext:
                fails.append(f"HTML 含 {len(ext)} 处外链")
            for tag in ("div", "table", "tr", "td", "section", "details", "ul", "li"):
                o = len(re.findall(r"<" + tag + r"(?:\s|>)", d))
                c = len(re.findall(r"</" + tag + r">", d))
                if o != c:
                    warns.append(f"标签 {tag} 开 {o} / 闭 {c}（模板 JS 字符串可能干扰计数，人工确认）")
    else:
        warns.append("未传 HTML 路径，跳过单文件性检查")

    # --- 汇总 ---
    print("\n" + "=" * 56)
    for w in warns:
        print("[WARN]", w)
    for f in fails:
        print("[FAIL]", f)
    if fails:
        print(f"\nRESULT: FAIL ({len(fails)}) — 修复后重建，不要交付")
        return 1
    print(f"\nRESULT: PASS — 长难句 {checked} 句均为逐字完整原句")
    return 0


if __name__ == "__main__":
    sys.exit(main())
