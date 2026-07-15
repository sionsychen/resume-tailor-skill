#!/usr/bin/env python
"""
pdf_tools.py — Resume Tailor Skill 的 PDF 渲染 / 量测工具箱。

设计原则（都是实战踩出来的坑）：
- 边距只走一个信源：CSS @page。render() 不给 Playwright 传 margin。
- 单页与否、边距、换行，全部量真实 PDF（pymupdf），不靠 HTML 截图猜。
- measure() 会低估真实打印高度约 20-40px，差 <30px 时直接微调页边距。

用法示例：
    from pdf_tools import render, pages, measure, check_margins, line_count
    render("resume.html", "resume.pdf")
    print(pages("resume.pdf"))                 # -> 1
    print(measure("resume.html", side_mm=18))  # -> {'content_px':..,'avail_px':..,'over_px':..}

CLI：
    python pdf_tools.py render  resume.html resume.pdf
    python pdf_tools.py pages   resume.pdf
    python pdf_tools.py measure resume.html --side 18 --vert 8
    python pdf_tools.py preview resume.pdf preview.png
"""
import sys
import pathlib
import argparse


# ---------- 依赖自检 ----------
def ensure_deps():
    """确保 playwright + pymupdf + chromium 就位。"""
    missing = []
    try:
        import playwright  # noqa: F401
    except ImportError:
        missing.append("playwright")
    try:
        import fitz  # noqa: F401
    except ImportError:
        missing.append("pymupdf")
    if missing:
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", *missing], check=True)
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)


def _uri(path):
    return pathlib.Path(path).resolve().as_uri()


# ---------- 核心：渲染 ----------
def render(html, pdf):
    """
    Playwright 渲染 HTML -> PDF。
    关键：边距完全交给 CSS @page，这里不传 margin；prefer_css_page_size 让 CSS 尺寸生效。
    """
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(_uri(html), wait_until="networkidle")
        pg.pdf(path=str(pdf), print_background=True, prefer_css_page_size=True)
        b.close()
    return pdf


# ---------- 量测：页数 ----------
def pages(pdf):
    import fitz
    return len(fitz.open(str(pdf)))


# ---------- 量测：内容溢出 ----------
def measure(html, side_mm=18, vert_mm=8, page_w_mm=210, page_h_mm=297):
    """
    print 媒介下量内容高度 vs A4 可用高度。
    返回 {'content_px', 'avail_px', 'over_px'}；over_px>0 表示超出、需要压。
    注意：此值会低估真实打印高度约 20-40px。
    """
    from playwright.sync_api import sync_playwright
    content_w_px = round((page_w_mm - 2 * side_mm) / 25.4 * 96)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": content_w_px, "height": 1123})
        pg.goto(_uri(html), wait_until="networkidle")
        pg.emulate_media(media="print")
        h = pg.evaluate("document.body.scrollHeight")
        b.close()
    avail = round((page_h_mm - 2 * vert_mm) / 25.4 * 96)
    return {"content_px": h, "avail_px": avail, "over_px": h - avail}


# ---------- 量测：真实边距 ----------
def check_margins(pdf, page_index=0):
    """从真实 PDF 抽文字块边界，反推实际四边留白（mm）。用于验证边距真的生效。"""
    import fitz
    doc = fitz.open(str(pdf))
    pg = doc[page_index]
    bl = [b for b in pg.get_text("blocks") if b[4].strip()]
    if not bl:
        return None
    mm = lambda pt: round(pt / 72 * 25.4, 1)
    left = min(b[0] for b in bl)
    right = pg.rect.width - max(b[2] for b in bl)
    top = min(b[1] for b in bl)
    bottom = pg.rect.height - max(b[3] for b in bl)
    return {"left_mm": mm(left), "right_mm": mm(right),
            "top_mm": mm(top), "bottom_mm": mm(bottom)}


# ---------- 量测：某元素是否换行 ----------
def line_count(html, selector):
    """返回选择器命中的每个元素占几行（1 = 单行）。用于确认标题/定位句没被撑成两行。"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 657, "height": 1123})
        pg.goto(_uri(html), wait_until="networkidle")
        pg.emulate_media(media="print")
        res = pg.evaluate("""(sel) => {
            const out = [];
            document.querySelectorAll(sel).forEach(e => {
                const lh = parseFloat(getComputedStyle(e).lineHeight) || e.offsetHeight;
                out.push({text: e.innerText.slice(0,40), lines: Math.round(e.offsetHeight/lh)});
            });
            return out;
        }""", selector)
        b.close()
    return res


# ---------- 量测：渲染成图（人工/多模态审阅） ----------
def preview(pdf, png, page_index=0, dpi=115):
    import fitz
    fitz.open(str(pdf))[page_index].get_pixmap(dpi=dpi).save(str(png))
    return png


# ---------- CLI ----------
def _main():
    ensure_deps()
    ap = argparse.ArgumentParser(description="Resume Tailor PDF tools")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("render"); s.add_argument("html"); s.add_argument("pdf")
    s = sub.add_parser("pages"); s.add_argument("pdf")
    s = sub.add_parser("measure"); s.add_argument("html")
    s.add_argument("--side", type=float, default=18); s.add_argument("--vert", type=float, default=8)
    s = sub.add_parser("margins"); s.add_argument("pdf")
    s = sub.add_parser("lines"); s.add_argument("html"); s.add_argument("selector")
    s = sub.add_parser("preview"); s.add_argument("pdf"); s.add_argument("png")

    a = ap.parse_args()
    if a.cmd == "render":
        render(a.html, a.pdf); print(f"OK -> {a.pdf} ({pages(a.pdf)} page(s))")
    elif a.cmd == "pages":
        print(pages(a.pdf))
    elif a.cmd == "measure":
        print(measure(a.html, side_mm=a.side, vert_mm=a.vert))
    elif a.cmd == "margins":
        print(check_margins(a.pdf))
    elif a.cmd == "lines":
        for r in line_count(a.html, a.selector):
            print(r)
    elif a.cmd == "preview":
        preview(a.pdf, a.png); print(f"OK -> {a.png}")


if __name__ == "__main__":
    _main()
