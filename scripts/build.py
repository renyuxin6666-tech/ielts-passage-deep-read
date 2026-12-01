#!/usr/bin/env python3
"""Assemble a bilingual deep-reading HTML page from structured JSON + template.

Usage:
    python build.py content.json -o 输出.html
    python build.py content.json -o 输出.html --no-check

Why structured input: the raw HTML/JS approach keeps failing on three things --
unbalanced quotes inside the JS vocab literal, unclosed <section> tags, and
mismatched data-w keys. Writing content as JSON and letting this script emit the
markup removes all three failure modes by construction.
"""
import argparse
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"

REQUIRED_META = ["title", "kicker", "h1", "sub", "by", "chips", "footer"]
BLOCK_TAGS = ["section", "article", "div", "table", "tbody", "thead", "tr", "td", "th", "details", "main", "nav", "footer", "ul", "p", "figure", "figcaption"]


# ---------------------------------------------------------------- validation
def validate(data):
    errs, warns = [], []

    meta = data.get("meta") or {}
    for k in REQUIRED_META:
        if not meta.get(k):
            errs.append(f"meta.{k} 缺失")

    sections = data.get("sections") or []
    if not sections:
        errs.append("sections 为空")
    ids = [s.get("id") for s in sections]
    for i, s in enumerate(sections):
        if not s.get("id"):
            errs.append(f"sections[{i}].id 缺失")
        if not s.get("h2"):
            errs.append(f"sections[{i}] (id={s.get('id')}).h2 缺失")
        if not re.fullmatch(r"[A-Za-z][\w-]*", str(s.get("id", ""))):
            errs.append(f"sections[{i}].id 只能是字母开头的字母数字/连字符：{s.get('id')!r}")
    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        errs.append(f"section id 重复：{sorted(dup)}")

    # paragraphs
    for s in sections:
        for j, p in enumerate(s.get("paras") or []):
            if not (p.get("en") or p.get("cn")):
                errs.append(f"section {s.get('id')} para[{j}] 既无 en 也无 cn")

    vocab = data.get("vocab") or {}
    for k, v in vocab.items():
        if not isinstance(v, list) or len(v) != 4:
            errs.append(f"vocab[{k}] 必须是 4 元数组 [音标, 词性, 中文, 用法]")
        elif not v[2]:
            errs.append(f"vocab[{k}] 中文释义为空")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", k):
            errs.append(f"vocab 键不合法（只允许字母/数字/下划线/连字符）：{k!r}")

    # every data-w must resolve
    def all_strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, list):
            for x in o:
                yield from all_strings(x)
        elif isinstance(o, dict):
            for x in o.values():
                yield from all_strings(x)

    used = []
    for s in all_strings(data):
        used += re.findall(r"data-w=(?:[\"'])?([A-Za-z0-9_-]+)(?:[\"'])?", s)
    missing = sorted(set(used) - set(vocab))
    if missing:
        errs.append(f"正文标注了但词表里没有（会被渲染成普通文字）：{missing}")
    unused = sorted(set(vocab) - set(used))
    if unused:
        warns.append(f"词表里有但正文没标注（检查拼写，或确认它只是附录术语）：{unused}")

    raw = json.dumps(data, ensure_ascii=False)
    if vocab and 'vocabBody' not in raw:
        errs.append('有 vocab 但页面里找不到 <tbody id="vocabBody">，生词表不会渲染')

    return errs, warns, used


# ---------------------------------------------------------------- rendering
def esc_html(s):
    return html.escape(str(s), quote=False)


def render_nav(sections):
    out = []
    for s in sections:
        no = s.get("no") or ""
        if not no:
            idx = sections.index(s) + 1
            no = f"{idx:02d}"
        out.append(f'  <a href="#{s["id"]}"><span class="num">{esc_html(no)}</span>{esc_html(s["h2"])}</a>')
    return "\n".join(out)


def render_chips(chips):
    out = []
    for c in chips:
        if isinstance(c, str):
            out.append(f'    <span class="chip">{esc_html(c)}</span>')
        else:
            cls = f' class="chip {c["cls"]}"' if c.get("cls") else ' class="chip"'
            out.append(f'    <span{cls}>{esc_html(c["t"])}</span>')
    return "\n".join(out)


def render_oneline(lines):
    if not lines:
        return ""
    if isinstance(lines, str):
        lines = [lines]
    ps = "\n".join(f"    <p>{t}</p>" for t in lines)
    return ('  <div class="oneline">\n    <div class="lb">一句话</div>\n'
            f"{ps}\n  </div>")


def render_para(p):
    parts = ['  <article class="p">']
    pn, pt = p.get("pn"), p.get("pt")
    if pn or pt:
        inner = ""
        if pn:
            inner += f'<span class="pn">{esc_html(pn)}</span>'
        if pt:
            inner += f'<span class="pt">{esc_html(pt)}</span>'
        parts.append(f'    <div class="ph">{inner}</div>')
    if p.get("en"):
        parts.append(f'    <div class="en">{p["en"].strip()}</div>')
    if p.get("cn"):
        parts.append(f'    <div class="cn"><span class="lbl">译</span>{p["cn"].strip()}</div>')
    parts.append("  </article>")
    return "\n".join(parts)


def render_sections(sections):
    out = []
    for i, s in enumerate(sections):
        no = s.get("no") or f"{i + 1:02d}"
        out.append(f'\n<!-- ============ {no} ============ -->')
        out.append(f'<section class="sec" id="{s["id"]}">')
        enh = f'<span class="enh">{esc_html(s["enh"])}</span>' if s.get("enh") else ""
        out.append(f'  <div class="sec-h"><span class="no">{esc_html(no)}</span>'
                   f'<h2>{esc_html(s["h2"])}</h2>{enh}</div>')
        if s.get("lead"):
            out.append(f'  <p class="sec-lead">{s["lead"].strip()}</p>')
        for p in s.get("paras") or []:
            out.append("")
            out.append(render_para(p))
        if s.get("html"):
            out.append("")
            out.append(s["html"].strip())
        out.append("</section>")
    return "\n".join(out)


def make_figure(fig, rec):
    """把一个 embed.json 记录渲染成 <figure>。"""
    cap = re.sub(r"^\s*Fig(?:ure)?\.?\s*\d+\.?\s*", "", rec.get("caption", "")).strip()
    alt = f"Fig. {fig} · {cap}"
    src = (f'<span class="src">原文 p.{rec["page"]} · 点击放大</span>'
           if rec.get("page") else '<span class="src">点击放大</span>')
    return (f'<figure class="fig" id="fig{fig}">\n'
            f'<img src="{rec["uri"]}" alt="{alt}">\n'
            f'<figcaption><span class="fn">Fig. {fig}</span>{cap}{src}</figcaption>\n'
            f'</figure>')


def build(data, figs=None):
    tpl = TEMPLATE.read_text(encoding="utf-8")
    meta = data["meta"]
    sections = data["sections"]
    vocab = data.get("vocab") or {}

    repl = {
        "@@TITLE@@": esc_html(meta["title"]),
        "@@KICKER@@": esc_html(meta["kicker"]),
        "@@H1@@": meta["h1"],
        "@@SUB@@": meta["sub"],
        "@@BY@@": meta["by"],
        "@@CHIPS@@": render_chips(meta["chips"]),
        "@@TERMNOTE@@": esc_html(meta.get("termnote") or ""),
        "@@ONELINE@@": render_oneline(meta.get("oneline")),
        "@@FIGURE@@": (meta.get("figure") or "").strip(),
        "@@NAV@@": render_nav(sections),
        "@@SECTIONS@@": render_sections(sections),
        "@@FOOTER@@": meta["footer"],
        "@@VOCAB@@": json.dumps(vocab, ensure_ascii=False, indent=2),
    }
    out = tpl
    for k, v in repl.items():
        out = out.replace(k, v)

    leftover = re.findall(r"@@[A-Z_]+@@", out)
    if leftover:
        raise SystemExit(f"模板占位符未替换：{sorted(set(leftover))}")

    # 插图占位 <!--FIG:6--> → <figure>；没有 --figs 而存在占位则报错
    marks = re.findall(r"<!--\s*FIG:(\d+)\s*-->", out)
    if marks:
        if not figs:
            raise SystemExit(f"内容里有插图占位 {sorted(set(marks))}，但没有提供 --figs <embed.json>")
        missing = sorted({m for m in marks if m not in figs})
        if missing:
            raise SystemExit(f"embed.json 里缺少 Fig.{missing}")
        out = re.sub(r"<!--\s*FIG:(\d+)\s*-->", lambda m: make_figure(m.group(1), figs[m.group(1)]), out)
    return out


# ---------------------------------------------------------------- post checks
def post_check(path, doc):
    problems, notes = [], []

    for tag in BLOCK_TAGS:
        opened = len(re.findall(rf"<{tag}(\s|>)", doc))
        closed = doc.count(f"</{tag}>")
        if opened != closed:
            problems.append(f"<{tag}> 开合不配：{opened} 开 / {closed} 闭")

    n_words = len(re.findall(r"<b class=['\"]w['\"]", doc))
    notes.append(f"正文生词标注 {n_words} 处")

    scripts = re.findall(r"<script>(.*?)</script>", doc, re.S)
    for idx, js in enumerate(scripts):
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write(js)
                tmp = f.name
            r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True, timeout=25)
            if r.returncode != 0:
                problems.append(f"script[{idx}] 语法错误：{r.stderr.strip().splitlines()[:3]}")
            else:
                notes.append("JS 语法通过")
        except FileNotFoundError:
            notes.append("未检测到 node，跳过 JS 语法检查")
        except subprocess.TimeoutExpired:
            notes.append("JS 语法检查超时，跳过")
        finally:
            try:
                Path(tmp).unlink()
            except Exception:
                pass

    return problems, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("content", nargs="?", help="结构化内容 JSON")
    ap.add_argument("-o", "--out", help="输出 HTML 路径（默认与 JSON 同名）")
    ap.add_argument("--check-only", metavar="HTML", help="只校验一个已存在的 HTML，不生成")
    ap.add_argument("--figs", metavar="EMBED_JSON", help="extract_figs.py --embed 产出的插图数据")
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args()

    if a.check_only:
        p = Path(a.check_only)
        doc = p.read_text(encoding="utf-8")
        problems, notes = post_check(p, doc)
        for n in notes:
            print(f"  [info] {n}")
        if problems:
            print("\n[FAIL] 结构自检未通过：", file=sys.stderr)
            for x in problems:
                print(f"  - {x}", file=sys.stderr)
            sys.exit(2)
        print("  [ok] 结构自检通过")
        return

    if not a.content:
        ap.error("需要 content JSON，或使用 --check-only <html>")

    data = json.loads(Path(a.content).read_text(encoding="utf-8"))
    errs, warns, _ = validate(data)
    for w in warns:
        print(f"  [warn] {w}")
    if errs:
        print("\n[FAIL] 内容校验未通过：", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    figs = None
    if a.figs:
        figs = json.loads(Path(a.figs).read_text(encoding="utf-8"))
        print(f"  [info] 载入 {len(figs)} 张插图")

    doc = build(data, figs)
    out = Path(a.out) if a.out else Path(a.content).with_suffix(".html")
    out.write_text(doc, encoding="utf-8")

    print(f"[ok] 已写出 {out}  ({len(doc):,} 字符)")
    if not a.no_check:
        problems, notes = post_check(out, doc)
        for n in notes:
            print(f"  [info] {n}")
        if problems:
            print("\n[FAIL] 结构自检未通过：", file=sys.stderr)
            for p in problems:
                print(f"  - {p}", file=sys.stderr)
            sys.exit(2)
        print("  [ok] 结构自检通过")


if __name__ == "__main__":
    main()
