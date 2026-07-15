# PDF 渲染 —— 踩坑与解法 / PDF Rendering — Pitfalls & Fixes

> 这份文档记录把 HTML 简历渲成「美观单页 A4 PDF」时真实踩过的坑。照做能省几十次反复。

## 为什么是 headless Chrome + Playwright，而不是 pandoc / wkhtmltopdf / LaTeX

- **CSS 控制力**：简历排版全靠 CSS（Grid、flex、`@page`、精确字号行距）。Chrome 的渲染引擎对现代 CSS 支持最好。
- **中文字体稳**：Chrome 直接用系统字体（微软雅黑），不用配 LaTeX 的 CJK 宏包。
- **pandoc/wkhtmltopdf** 对 `@page` 边距、Grid、精确分页的支持都不如 Chrome。
- **Playwright > 直接命令行调 chrome.exe**：`pg.pdf()` 的 `prefer_css_page_size` 参数让 CSS `@page` 尺寸精确生效，且量测（`emulate_media("print")`）和渲染同一套引擎，结果一致。

## 坑 1：边距双信源 → 内容顶格或溢出（最坑）

**症状**：设了边距，PDF 里文字却贴着纸边（0mm），或莫名溢出。

**根因**：同时用了 CSS `@page { margin }` **和** Playwright `pdf(margin=...)`。两者会叠加或互相覆盖，行为不可预测。曾经出现 `@page margin:0` + 依赖 Playwright 参数，结果参数没生效，PDF 真实边距 0mm。

**解法**：**只用一个信源**。推荐把边距写进 CSS `@page`，Playwright 端 `pdf(prefer_css_page_size=True)` 且不传 margin。`pdf_tools.render()` 已按此实现。

## 坑 2：靠 HTML 截图判断排版 → 被媒介差异欺骗

**症状**：截 HTML（screen 媒介）看着放得下、边距也对，导出 PDF 却溢出/顶格。

**根因**：screen 媒介和 print 媒介的盒模型、`@page` 生效方式不同。更糟的是「HTML + 手动加 padding 模拟页边距」的截图，和真实 PDF 毫无关系。

**解法**：**永远量真实 PDF**。用 `pdf_tools.check_margins()` 抽 PDF 文字块反推真实边距，用 `pdf_tools.preview()` 把 PDF 页渲成图给人/多模态看。要量内容高度就 `emulate_media("print")`。

## 坑 3：`measure()` 低估真实打印高度

**症状**：`measure()` 说只超 26px，收了边距和间距还是 2 页。

**根因**：浏览器 `scrollHeight`（连续流）和打印分页（离散页盒）的高度算法有差异，`measure` 会低估约 20-40px。

**解法**：把 `measure` 当**粗略指南针**而非精确尺。差 <30px 时别死抠内容间距，直接把上下页边距收 1-2mm 最快见效。真页数以 `pages()` 为准。

## 坑 4：`break-inside: avoid` 把整块推到下一页

**症状**：内容明明差一点点就够，却整块（一段经历/整个技能区）跳到第二页。

**根因**：给 `.job` 等加了 `break-inside: avoid`（防止一段经历被拦腰截断，这是对的），但当它卡在分页线附近时，会被整块下推。

**解法**：先判断是不是它 —— 临时注入 `.job{break-inside:auto !important;}` 再渲染，看页数变化。确认后：要么给末尾几节加 `.tight` 类抢出空间，要么微调字号让该块整体上移。**不要**为了单页而去掉 avoid（会导致经历被难看地截断）。

## 压单页的标准顺序（从不伤可读性到伤）

1. `measure()` 量超多少 px。
2. 收**段间距 / section 间距**（`margin-bottom`、`.section margin-top`）—— 不动 `line-height`。
3. 收**上下页边距**（10mm → 8mm → 7mm → 6mm，6mm 是安全下限）。
4. 末尾 1-2 节加 `.tight` 类（更小的 section 间距）。
5. **最后**降字号：一次 0.2-0.5pt。中文正文安全下限约 9.3pt，英文约 8.8pt。
6. 每步后 `render` + `pages` 复验，别一次改一堆。

## 中英差异

- 英文单词占宽大、断行少，**通常比中文更难压单页**。同一份内容，英文版往往要比中文版小 0.3-0.5pt 或多收一点边距。
- 中文无空格，长行会一直排到边界才断；英文靠空格断词，可能提前换行留下右侧空白。

## 单行标题被撑成两行

**症状**：定位句或「公司·职位·产品」被撑成两行，难看。

**解法**：用 `pdf_tools.line_count(html, ".tagline")` 确认是否 >1 行。是的话，对该元素单独降 0.3-0.5pt 字号（不动全局），或缩短文案。降幅很小时肉眼看不出字号差，但换行消失。
