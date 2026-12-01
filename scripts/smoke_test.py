#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键冒烟测试：模拟「克隆仓库 → 把骨架复制到工作区」的真实用法。

链路：assets/content_skeleton.py → demo-content.json → scripts/build.py
      → demo.html → scripts/check_page.py 全项自检。

全部产物写在临时目录，不往仓库里落文件。克隆后先跑它，确认渲染器与
自检脚本在你的 Python 环境里可用，再开始填自己的文章。
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def run(args, cwd=None):
    cmd = [str(a) for a in args]
    print("\n$ " + " ".join(cmd), flush=True)
    r = subprocess.run(
        cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace",
    )
    print((r.stdout or "").rstrip())
    if r.returncode != 0:
        raise SystemExit(f"[FAIL] 退出码 {r.returncode}: {' '.join(cmd)}")
    return r.stdout or ""


def main():
    for rel in ("scripts/build.py", "scripts/check_page.py",
                "assets/content_skeleton.py", "assets/template.html"):
        if not (ROOT / rel).is_file():
            raise SystemExit(f"[FAIL] 缺文件: {rel}")

    # 发布前静态检查：Python 源码里不许残留打包者的本机绝对路径。
    # 检测串故意拆开拼接，否则本文件会命中自己，造成误报。
    bad_paths = ("C:/" + "Users/", "C:\\" + "Users\\")
    for p in sorted(ROOT.rglob("*.py")):
        text = p.read_text(encoding="utf-8")
        for bad in bad_paths:
            if bad in text:
                print(f"[WARN] {p.relative_to(ROOT)} 含本机绝对路径: {bad}")

    with tempfile.TemporaryDirectory(prefix="deepread-smoke-") as td:
        work = Path(td)
        shutil.copy2(ROOT / "assets" / "content_skeleton.py", work / "make_demo_content.py")

        run([PY, work / "make_demo_content.py"], cwd=work)
        cj = work / "demo-content.json"
        hp = work / "demo.html"
        if not cj.exists():
            raise SystemExit("[FAIL] 骨架没有生成 demo-content.json")

        run([PY, ROOT / "scripts" / "build.py", cj, "-o", hp])
        out = run([PY, ROOT / "scripts" / "check_page.py", cj, hp])
        if "RESULT: PASS" not in out:
            raise SystemExit("[FAIL] check_page.py 未返回 PASS")

        doc = hp.read_text(encoding="utf-8")
        if "@@" in doc:
            raise SystemExit("[FAIL] HTML 里仍有未替换的模板占位符 @@")
        ext = re.findall(r"(?:src|href)\s*=\s*['\"]https?://", doc, re.I)
        if ext:
            raise SystemExit(f"[FAIL] 成品含 {len(ext)} 处外链")

        print(f"\nSMOKE TEST PASS  |  {len(doc):,} 字符单文件 HTML  |  0 外链"
              "  |  长难句逐字检查通过")


if __name__ == "__main__":
    main()
