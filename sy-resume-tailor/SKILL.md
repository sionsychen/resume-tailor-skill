---
name: sy-resume-tailor
description: Use when tailoring a resume (and optional cover letter) to a specific job posting, and producing a beautiful single-page PDF in Chinese and/or English. Triggers include "针对这个岗位改简历" "帮我改简历" "tailor my resume to this JD" "根据招聘链接改简历" "生成简历 PDF" "写求职信 / cover letter" "简历排版更美观" "把简历压成一页". Given a JD (URL or text) + an existing resume (PDF/DOCX/MD), it re-positions the resume to hit the JD's keywords, produces bilingual Markdown + styled HTML, and renders pixel-verified single-page A4 PDFs via headless Chrome + Playwright. All personal data stays in the user's files — this skill ships only method + placeholder templates.
allowed-tools: Read Write Edit Glob Grep Bash(python *) Bash(pip install *) Bash(mkdir *) Bash(ls *) Bash(cp *) Bash(mv *) Bash(rm *) WebFetch AskUserQuestion
---

# Resume Tailor Skill（通用版 / generic）

把「一份现有简历 + 一个目标岗位（JD）」转成 **命中 JD 关键词、中英双版、美观单页 A4 PDF** 的求职材料（简历 + 可选求职信）。

**隐私红线**：本 skill **只包含方法论 + 占位符模板**，不含任何真实个人信息。用户的姓名 / 电话 / 邮箱 / 真实经历只存在于用户自己的文件里，绝不写进 skill 或示例。示例一律用虚构人物（如 `Jane Doe`）。

主索引在本文件；渲染规则细节见 `references/pdf-rendering.md`；可复制启动文件在 `templates/`；PDF 生成器在 `scripts/`。

---

## 0. Iron Rule：定位先行，排版靠量测，别靠肉眼

三条铁律，违反任何一条都会翻车（都是实战踩出来的）：

1. **先对靶心再动笔**：JD 要什么，简历的排序就往哪走。最对口的经历顶到最前，哪怕它在旧简历里被压在末尾。**不要照搬旧简历的定位** —— 旧简历可能是为别的岗位写的。
2. **单页与否靠量测，不靠猜**：是否单页、边距多少、某行是否换行，**必须用脚本量真实 PDF**（见 `scripts/pdf_tools.py`），不能截 HTML 模拟图判断（媒介差异会骗你）。
3. **PDF 边距只走一个信源**：边距写进 CSS `@page`，Playwright 的 `pdf()` **不传 margin 参数**（`prefer_css_page_size=True`）。两处都设会叠加或互相覆盖，导致内容顶格或溢出。

---

## 1. 工作流总览

```
JD (URL/文本)  +  旧简历 (PDF/DOCX/MD)
        │
        ▼
① 解析 JD：抽岗位类型、必需/加分项、关键词          （WebFetch / Read）
② 读旧简历：清点手里的“弹药”（经历/技能/项目）      （Read）
③ 对靶：哪些经历直接命中 JD？重新排序、重新贴关键词    （判断 + 必要时 AskUserQuestion）
④ 出内容：中/英 Markdown（纯文本，便于贴申请系统）    （Write）
⑤ 套模板：填进 HTML 模板（占位符 → 真实内容）          （templates/ + Edit）
⑥ 渲 PDF：Playwright 渲染 → 量测 → 压单页 → 再验     （scripts/pdf_tools.py）
⑦ 交付：中英 × {简历, 求职信} × {md, html, pdf}
```

**关键决策点用 `AskUserQuestion` 问用户，别自己拍板**：
- 定位方向（转向对口岗位 vs 保守微调）
- 是否出英文版 / 求职信
- 量化数据（有真实数字？还是用相对量级 "约缩短 30%"？）
- 单页 vs 宽边距的取舍（内容多时二者冲突）

---

## 2. 第①步：解析 JD

- URL → `WebFetch`，prompt 要求逐条抽取：job title、team、location、responsibilities、required qualifications、preferred qualifications。
- 提炼出 **岗位类型定性**（例：数值/经济系统岗 vs 工具岗 vs 玩法岗）—— 这决定后面所有排序。
- 列出 **必须命中的关键词清单**（JD 原词，如 "progression"、"economy"、"mathematical modeling"、"shipped title"），后面每条经历尽量贴着这些词改写。

## 3. 第②③步：清点弹药 + 对靶

- 读旧简历，把每段经历/项目拆成「可复用的能力点」。
- **对靶**：拿 JD 关键词逐条匹配经历。命中的顶到最前、写透；不相关的压缩或删。
- ⚠️ **常见错误**：旧简历若为别的定位写的，它的排序/标题会误导你。以 JD 为准重排。
- 硬指标先自检是否满足（年限、shipped title、语言、特定引擎年限），满足的要在简历里显式露出来。

## 4. 第④⑤步：出内容 + 套模板

- 先写 **Markdown**（`references/content-guide.md` 有锋利化写法：动作+对象+量化结果，弱动词替换表）。
- Markdown 便于贴到申请系统 / 邮件正文；HTML/PDF 用于正式投递附件。
- HTML 用 `templates/resume.html` + `templates/cover-letter.html`，把 `[[占位符]]` 换成真实内容。
- 中英各一份 HTML。英文单词占宽更大，通常比中文更难压单页 —— 预留字号下调空间。

## 5. 第⑥步：渲 PDF（核心，最容易翻车）

**必须用 `scripts/pdf_tools.py`**，它封装了三件事：
1. `render(html, pdf)` — Playwright 渲染，CSS `@page` 控边距，不传 margin 参数。
2. `pages(pdf)` — 用 pymupdf 数真实页数。
3. `measure(html, side_mm, vert_mm)` — print 媒介下量内容高度 vs A4 可用高度，精确报「超 N px」。
4. `check_margins(pdf)` / `line_count(html, selector)` — 验真实边距、验某元素是否换行。

**压单页的正确顺序**（从"不伤可读性"到"伤"）：
1. 先量超多少 px（`measure`）。
2. 收 **段间距 / section 间距**（不动行距 —— 行距是呼吸感）。
3. 收 **上下页边距**（如 10mm → 8mm → 7mm）。
4. 最后才 **降字号**（一次 0.2-0.5pt；中文可到 9.3pt，英文可到 8.8pt 仍清晰）。
5. 每步都重新 `render` + `pages` 验证，别一次改一堆。

**注意**：`measure` 会低估实际打印高度约 20-40px（分页盒模型差异）。差 <30px 时直接微调边距最快，别死抠内容。

## 6. 第⑦步：交付 + 清理

- 交付清单：中英 × {简历, 求职信} × {`.md`, `.html`, `.pdf`}。
- 删掉所有临时预览图（`*_preview.png` / `pv*.png` / `chk*.png`）。
- 提醒用户两件事：① 估算的量化数字（如 "约 30%"）面试要能自圆其说；② 求职信抬头若拿到具体招聘官名字，换掉泛称。

---

## 7. 环境依赖

首次用先确认（`scripts/pdf_tools.py` 顶部有 `ensure_deps()` 可自动装）：
- **Chrome / Chromium**（Playwright 自带，或系统已装）
- Python 包：`playwright`（+ `playwright install chromium`）、`pymupdf`
- 中文字体：Windows 自带「微软雅黑」；无中文字体会导致中文 PDF 乱码/方块。

```bash
pip install playwright pymupdf -q
python -m playwright install chromium
```

---

## 8. 设计规范（美观基线）

模板已内置，改配色改 `--accent` 即可：
- **强调色**：一个品牌色（默认低饱和红 `#b8322d`），只用于小节标题标记、公司名、分隔线。别多色。
- **小节标题**：不用满宽粗色线（太重）。用「**强调色小竖条 + 淡灰细线**」。
- **Header**：姓名下一条定位句（强调色）+ 一句 summary + 一行联系方式，底部一条深色 2px 分隔线收口。
- **技能区**：用 CSS Grid 两列（label 列固定宽 + 内容列 `1fr`），避免 label 宽度不齐、内容换行错位。
- **字体**：中文「微软雅黑」，英文 "Segoe UI"。正文行距 1.3-1.4 求呼吸感。
- **单页**：欧美初筛偏爱单页简历；6 年以内经验应能压进一页。

详见 `references/design-system.md`。
