---
name: sy-resume-tailor
description: Use when tailoring a resume (and optional cover letter) to a specific job posting, and producing a beautiful single-page PDF in Chinese and/or English. Triggers include "tailor my resume to this JD" "help me revise my resume" "针对这个岗位改简历" "生成简历 PDF" "write a cover letter" "make my resume prettier" "fit my resume to one page". Given a JD (URL or text) + an existing resume (PDF/DOCX/MD), it re-positions the resume to hit the JD's keywords, produces bilingual Markdown + styled HTML, and renders pixel-verified single-page A4 PDFs via headless Chrome + Playwright. All personal data stays in the user's files — this skill ships only method + placeholder templates.
allowed-tools: Read Write Edit Glob Grep Bash(python *) Bash(pip install *) Bash(mkdir *) Bash(ls *) Bash(cp *) Bash(mv *) Bash(rm *) WebFetch AskUserQuestion
---

# Resume Tailor Skill (generic)

Turn "an existing resume + a target job posting (JD)" into application materials that **hit the JD's keywords, come in Chinese + English, and render as a beautiful single-page A4 PDF** (resume + optional cover letter).

**Privacy line**: this skill contains **method + placeholder templates only** — no real personal data. The user's name / phone / email / real history live only in the user's own files, never in the skill or its examples. Examples use a fictional person (e.g. `Jane Doe`).

Main index is this file; rendering details in `references/pdf-rendering.md`; copy-to-start files in `templates/`; the PDF generator in `scripts/`.

---

## 0. Iron Rules: position first, measure don't eyeball, one margin source

Three rules; breaking any one causes failures (all learned the hard way):

1. **Aim before you write**: whatever the JD wants drives the ordering. The most relevant experience goes to the top — even if the old resume buried it. **Do not inherit the old resume's positioning** — it may have been written for a different role.
2. **Single-page is measured, not guessed**: whether it fits one page, the real margins, whether a line wraps — **measure the real PDF with the script** (`scripts/pdf_tools.py`). Never judge from an HTML screenshot (media differences will lie to you).
3. **One source for PDF margins**: put margins in CSS `@page`, and do **not** pass a margin arg to Playwright's `pdf()` (`prefer_css_page_size=True`). Setting both stacks or overrides, causing edge-to-edge text or overflow.

---

## 1. Workflow overview

```
JD (URL/text)  +  old resume (PDF/DOCX/MD)
        │
        ▼
① Parse JD: role type, required/bonus quals, keywords     (WebFetch / Read)
② Read old resume: inventory the "ammo" (roles/skills)     (Read)
③ Aim: which experience hits the JD? re-order, re-keyword  (judgment + AskUserQuestion)
④ Content: CN/EN Markdown (plain text for ATS/paste)       (Write)
⑤ Template: fill HTML templates (placeholders → real)      (templates/ + Edit)
⑥ Render PDF: Playwright → measure → fit one page → verify (scripts/pdf_tools.py)
⑦ Deliver: CN/EN × {resume, cover letter} × {md, html, pdf}
```

**Ask the user at decision points, don't self-decide** (via `AskUserQuestion`):
- Positioning direction (pivot to the target role vs conservative touch-up)
- Whether to produce an English version / a cover letter
- Quantified data (real numbers? or relative magnitudes like "cut ~30%"?)
- Single-page vs wide-margin tradeoff (they conflict when content is long)

---

## 2. Step ①: Parse the JD

- URL → `WebFetch`, prompt it to extract verbatim: job title, team, location, responsibilities, required quals, preferred quals.
- Nail down the **role type** (e.g. economy/systems-numerical vs tooling vs gameplay) — this drives all ordering.
- List the **must-hit keywords** (JD's own words, e.g. "progression", "economy", "mathematical modeling", "shipped title"); rewrite each bullet toward these.

## 3. Steps ②③: Inventory + aim

- Read the old resume; break each role/project into reusable capability points.
- **Aim**: match JD keywords to experience. Hits go top and get written in full; irrelevant items shrink or get cut.
- ⚠️ **Common mistake**: an old resume written for a different angle will mislead the ordering. Re-order by the JD.
- Self-check hard requirements first (years, shipped title, language, specific-engine years) and surface the ones you meet explicitly.

## 4. Steps ④⑤: Content + templates

- Write **Markdown** first (`references/content-guide.md` has the sharpening method: action + object + quantified result; weak-verb replacement table).
- Markdown is for pasting into application systems / email body; HTML/PDF is the formal attachment.
- Use `templates/resume.html` + `templates/cover-letter.html`; replace `[[placeholders]]` with real content.
- One HTML per language. English words are wider, so EN usually is harder to fit one page than CN — leave room to drop the font size.

## 5. Step ⑥: Render PDF (core, most failure-prone)

**Always use `scripts/pdf_tools.py`**, which wraps:
1. `render(html, pdf)` — Playwright render, CSS `@page` controls margin, no margin arg.
2. `pages(pdf)` — count real pages via pymupdf.
3. `measure(html, side_mm, vert_mm)` — under print media, content height vs A4 usable height; reports "over by N px".
4. `check_margins(pdf)` / `line_count(html, selector)` — verify real margins, verify whether an element wrapped.

**Correct order to fit one page** (least → most harmful to readability):
1. Measure the overflow in px (`measure`).
2. Tighten **paragraph / section spacing** (leave line-height alone — that's the breathing room).
3. Tighten **top/bottom page margins** (e.g. 10mm → 8mm → 7mm).
4. Only then **drop the font size** (0.2-0.5pt at a time; CN down to ~9.3pt, EN down to ~8.8pt still readable).
5. Re-`render` + `pages` after each step; don't change many things at once.

**Note**: `measure` under-estimates real print height by ~20-40px (pagination box-model differences). When under 30px, just nudge the margin — don't over-tighten content.

## 6. Step ⑦: Deliver + clean up

- Deliverables: CN/EN × {resume, cover letter} × {`.md`, `.html`, `.pdf`}.
- Delete all temp preview images (`*_preview.png` / `pv*.png` / `chk*.png`).
- Remind the user of two things: ① estimated numbers (e.g. "~30%") must be defensible in an interview; ② if a specific hiring manager's name is known, replace the generic salutation in the cover letter.

---

## 7. Environment

Confirm first-time use (`scripts/pdf_tools.py` has `ensure_deps()` to auto-install):
- **Chrome / Chromium** (bundled with Playwright, or system-installed)
- Python packages: `playwright` (+ `playwright install chromium`), `pymupdf`
- CJK font: Windows ships "Microsoft YaHei"; without a CJK font, Chinese PDFs render as tofu boxes.

```bash
pip install playwright pymupdf -q
python -m playwright install chromium
```

---

## 8. Design system (beauty baseline)

Built into templates; change `--accent` to recolor:
- **Accent color**: one brand color (default muted red `#b8322d`), only for section-title marks, company names, dividers. Not multiple colors.
- **Section titles**: no full-width heavy color rule (too heavy). Use "**accent vertical bar + faint gray thin line**".
- **Header**: name, a positioning line (accent), a one-line summary, one contact line, closed off with a dark 2px divider.
- **Skills**: CSS Grid two columns (fixed-width label + `1fr` content) to avoid ragged labels / wrapped content.
- **Fonts**: CN "Microsoft YaHei", EN "Segoe UI". Body line-height 1.3-1.4 for breathing room.
- **Single page**: Western first-pass screening favors single-page resumes; ≤6 years of experience should fit one page.

See `references/design-system.md`.
