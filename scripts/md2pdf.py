#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 Markdown 报告渲染成统一样式的 A4 PDF（用无头 Chromium 打印）。

用法:
  python md2pdf.py 报告.md                  # 输出到同目录 报告.pdf
  python md2pdf.py 报告.md -o 输出.pdf
  python md2pdf.py *.md -d 输出目录/

依赖: Python 3、markdown 库 (pip install markdown)、以及一个 Chromium 内核浏览器
      (Microsoft Edge / Google Chrome / Chromium)。全程离线，不联网。
样式来自同目录上一层的 assets/report.css。

设计要点(踩过的坑):
  - 每次转换用独立的 --user-data-dir，避免多文件共用 profile 时浏览器单例抢锁、
    导致大批 --print-to-pdf 静默失败。
"""
import argparse, os, sys, shutil, subprocess, tempfile, time, pathlib, html as htmllib

HERE = pathlib.Path(__file__).resolve().parent
CSS_PATH = HERE.parent / "assets" / "report.css"


def find_browser():
    """跨平台找一个 Chromium 内核浏览器；可用环境变量 MD2PDF_BROWSER 覆盖。"""
    env = os.environ.get("MD2PDF_BROWSER")
    if env and os.path.exists(env):
        return env
    candidates = []
    if sys.platform.startswith("win"):
        for base in (os.environ.get("PROGRAMFILES", ""),
                     os.environ.get("PROGRAMFILES(X86)", ""),
                     os.environ.get("LOCALAPPDATA", "")):
            if not base:
                continue
            candidates += [
                os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
            ]
    elif sys.platform == "darwin":
        candidates += [
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
    else:
        for name in ("microsoft-edge", "google-chrome", "chromium",
                     "chromium-browser", "chrome"):
            p = shutil.which(name)
            if p:
                candidates.append(p)
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return None


def md_to_html(md_text, title):
    import markdown
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "sane_lists"])
    css = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
    return ("<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
            f"<title>{htmllib.escape(title)}</title><style>{css}</style></head>"
            f"<body>{body}</body></html>")


def convert(md_path, pdf_path, browser):
    md_text = pathlib.Path(md_path).read_text(encoding="utf-8")
    html = md_to_html(md_text, pathlib.Path(md_path).stem)
    tmp = tempfile.gettempdir()
    html_path = os.path.join(tmp, pathlib.Path(md_path).stem + ".md2pdf.html")
    pathlib.Path(html_path).write_text(html, encoding="utf-8")
    udir = tempfile.mkdtemp(prefix="md2pdf_profile_")
    out_dir = os.path.dirname(os.path.abspath(pdf_path)) or "."
    os.makedirs(out_dir, exist_ok=True)
    if os.path.exists(pdf_path):
        try:
            os.remove(pdf_path)
        except OSError:
            pass
    cmd = [browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
           "--no-first-run", "--no-default-browser-check",
           f"--user-data-dir={udir}", f"--print-to-pdf={pdf_path}",
           pathlib.Path(html_path).as_uri()]
    ok = False
    for _ in range(3):
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=120)
        except Exception as e:  # noqa
            print(f"  ! {e}", file=sys.stderr)
        for _ in range(15):
            if os.path.exists(pdf_path):
                break
            time.sleep(1.0)
        if os.path.exists(pdf_path):
            ok = True
            break
    shutil.rmtree(udir, ignore_errors=True)
    try:
        os.remove(html_path)
    except OSError:
        pass
    return ok


def main():
    ap = argparse.ArgumentParser(description="Markdown -> 统一样式 A4 PDF (无头 Chromium)。")
    ap.add_argument("inputs", nargs="+", help="输入 .md 文件(可多个)")
    ap.add_argument("-o", "--output", help="输出 PDF 路径(仅单个输入时有效)")
    ap.add_argument("-d", "--outdir", help="输出目录(默认与输入同目录)")
    args = ap.parse_args()

    browser = find_browser()
    if not browser:
        print("ERROR: 未找到 Chromium 内核浏览器(Edge/Chrome/Chromium)。"
              "请安装其一，或用环境变量 MD2PDF_BROWSER 指定其路径。", file=sys.stderr)
        sys.exit(1)
    try:
        import markdown  # noqa
    except ImportError:
        print("ERROR: 缺少依赖。请运行: pip install markdown", file=sys.stderr)
        sys.exit(1)

    n_ok = 0
    for md in args.inputs:
        stem = pathlib.Path(md).stem
        if args.output and len(args.inputs) == 1:
            pdf = args.output
        elif args.outdir:
            pdf = os.path.join(args.outdir, stem + ".pdf")
        else:
            pdf = os.path.join(os.path.dirname(os.path.abspath(md)), stem + ".pdf")
        if convert(md, pdf, browser):
            print(f"OK  : {pdf} ({os.path.getsize(pdf)//1024} KB)")
            n_ok += 1
        else:
            print(f"FAIL: {md}", file=sys.stderr)
    print(f"DONE: {n_ok}/{len(args.inputs)}")
    sys.exit(0 if n_ok == len(args.inputs) else 1)


if __name__ == "__main__":
    main()
