# Resume Tailor Skill

[English](#english) · [中文](#中文)

An [Agent Skill](https://docs.claude.com/en/docs/claude-code/skills) that tailors a resume to a specific job posting and produces a beautiful, single-page A4 PDF in Chinese and/or English.

> **Privacy by design.** This skill ships **method + placeholder templates only**. It contains no personal data. Your name, phone, email, and real history live only in your own working files — never in this repo. Examples use a fictional person.

---

## English

### What it does

Given **a job posting (URL or text)** + **your existing resume (PDF/DOCX/Markdown)**, this skill:

1. **Parses the JD** — extracts role type, required/bonus qualifications, and the must-hit keywords.
2. **Re-positions your resume** — re-orders and rewrites your experience to hit those keywords (instead of inheriting the old resume's positioning, which may have been written for a different role).
3. **Produces bilingual content** — Chinese and/or English, as Markdown (for pasting into application systems) + styled HTML.
4. **Renders pixel-verified PDFs** — single-page A4 via headless Chrome + Playwright, with margins and page count measured against the real PDF (not guessed from a screenshot).
5. **Optionally writes a matching cover letter** in the same visual style.

### Why it's more than a template

The hard part of a resume isn't formatting — it's **aiming** (which experience matters for *this* role) and **fitting one page without it looking cramped**. This skill encodes both: a positioning method, a content-sharpening guide, and a PDF pipeline that has already been debugged against the real pitfalls (margin double-sourcing, screenshot-vs-print media lies, `break-inside` page pushes). See [`references/pdf-rendering.md`](sy-resume-tailor/references/pdf-rendering.md).

### Requirements

```bash
pip install playwright pymupdf
python -m playwright install chromium
```

- A CJK font (e.g. "Microsoft YaHei" on Windows) is required for Chinese PDFs.
- Chrome/Chromium is bundled with Playwright.

### Usage

This is a [Claude Code](https://claude.com/claude-code) skill. Install by placing `sy-resume-tailor/` where your skills live, then trigger it naturally:

> "Tailor my resume to this JD: <link>"
> "针对这个岗位改简历"
> "Make my resume prettier and fit it to one page"

The PDF toolkit can also be used standalone:

```bash
python sy-resume-tailor/scripts/pdf_tools.py render  resume.html resume.pdf
python sy-resume-tailor/scripts/pdf_tools.py pages   resume.pdf
python sy-resume-tailor/scripts/pdf_tools.py measure resume.html --side 18 --vert 8
```

### Structure

```
sy-resume-tailor/
├── SKILL.md            # main workflow (Chinese)
├── SKILL.en.md         # main workflow (English)
├── templates/
│   ├── resume.html         # single-page resume template (placeholders)
│   └── cover-letter.html   # cover-letter template (placeholders)
├── references/
│   ├── pdf-rendering.md    # rendering pitfalls & fixes
│   ├── content-guide.md    # content-sharpening method
│   └── design-system.md    # visual design rules
└── scripts/
    └── pdf_tools.py        # Playwright + pymupdf render / measure toolkit
```

### License

MIT — see [LICENSE](LICENSE).

---

## 中文

### 它做什么

给定**一个招聘岗位（链接或文本）** + **你现有的简历（PDF/DOCX/Markdown）**，这个 skill 会：

1. **解析 JD** —— 抽出岗位类型、必需/加分项、必须命中的关键词。
2. **重新定位简历** —— 重排并改写你的经历去命中这些关键词（而不是照搬旧简历的定位，旧简历可能是为别的岗位写的）。
3. **产出中英内容** —— 中文和/或英文，Markdown 版（便于贴进申请系统）+ 带样式 HTML。
4. **渲染像素级校验的 PDF** —— headless Chrome + Playwright 出美观单页 A4，边距和页数都**量真实 PDF**，不靠截图猜。
5. **可选：写配套求职信**，同一套视觉风格。

### 为什么不只是个模板

简历难的不是排版，而是**对靶**（哪些经历对*这个*岗位重要）和**压进一页还不显得挤**。这个 skill 把两件事都沉淀下来：一套定位方法、一份文案锋利化指南，以及一条**已经对着真实坑调试过**的 PDF 管线（边距双信源、截图 vs 打印媒介的欺骗、`break-inside` 翻页）。详见 [`references/pdf-rendering.md`](sy-resume-tailor/references/pdf-rendering.md)。

### 环境依赖

```bash
pip install playwright pymupdf
python -m playwright install chromium
```

- 中文 PDF 需要 CJK 字体（Windows 自带「微软雅黑」）。
- Chrome/Chromium 由 Playwright 自带。

### 用法

这是一个 [Claude Code](https://claude.com/claude-code) skill。把 `sy-resume-tailor/` 放到你的 skills 目录，然后自然触发：

> 「针对这个岗位改简历：<链接>」
> 「帮我改简历，压成一页更美观」

其中的 PDF 工具也可独立使用：

```bash
python sy-resume-tailor/scripts/pdf_tools.py render  resume.html resume.pdf
python sy-resume-tailor/scripts/pdf_tools.py pages   resume.pdf
python sy-resume-tailor/scripts/pdf_tools.py measure resume.html --side 18 --vert 8
```

### 目录结构

```
sy-resume-tailor/
├── SKILL.md            # 主流程（中文）
├── SKILL.en.md         # 主流程（英文）
├── templates/          # 简历 / 求职信 HTML 模板（占位符）
├── references/         # 渲染坑 / 文案 / 设计规范
└── scripts/pdf_tools.py  # Playwright + pymupdf 渲染/量测工具
```

### 许可

MIT —— 见 [LICENSE](LICENSE)。
