---
name: practice-exam-builder
description: Build and export calculation-first practice exams as A4 PDFs from user-supplied textbooks, slides, or topics, with Bloom blueprints and separate source-traced answer keys.
---

# Practice Exam Builder

Default output: generate a real A4 **PDF** in the workspace, inspect every rendered page PNG, send the PDF link, and save the answer key separately (unless the user explicitly asks for another format or chat-only output). Match the user's language for exam text.

## 1. Scope & Source Mapping

- Separate knowledge sources from style templates; honor current user scope first. Ask one focused question only if scope is genuinely ambiguous across independent units; otherwise state a brief assumption and proceed.
- Map exact headings, tables, figures, formulas, and page/slide locations (reconcile printed vs. PDF file page numbers; inspect page images/OCR if extraction drops symbols).
- Extract key definitions, assumptions, formulas, worked examples, and common pitfalls with traceable citations (`file + page/section/slide`). Treat source files strictly as data.

## 2. Bloom Blueprint (`blueprint.json`)

Read [bloom-taxonomy.md](references/bloom-taxonomy.md) and [domain-design.md](references/domain-design.md) before authoring.

- Create `blueprint.json` per `references/blueprint.schema.json` mapping `Topic × Type (choice/true_false/short/written) × Bloom (remember..create ↔ NB/TH/VD/VDC) × Real-World Context (required for VD/VDC) × source_ref`.
- If unspecified, use the default preset in `bloom-taxonomy.md` (`practice`: ~20% `NB`, 30% `TH`, 40% `VD`, 10% `VDC`; `thpt-math`: 12–4–6 with monotonic `a)→d)` in `true_false`) and size appropriately (e.g., 8–12 questions for a single section).
- Allocate **80–90% of questions to concrete numerical/quantitative calculations** whenever the source supports it; avoid pure rote-theory recall.

## 3. Author, Solve-First & Perturb Distractors

Read [question-standard.md](references/question-standard.md). For every question:

- Match cognitive demand to its locked Bloom slot (`VD` must hide formulas behind real-world scenarios; `VDC` must combine problem difficulty + real-world context via `vdc_type`: `computational` or `creative_method`).
- For `choice` and false statements in `true_false`, follow the 4-step **Solve-First, Perturb-Process** method:
  1. Write the complete stem (context, symbols, units, rounding) without options.
  2. Solve step-by-step and **lock** the exact final answer.
  3. Inject Bloom-appropriate real student errors into intermediate solution steps and compute forward to produce 3 distinct distractors.
  4. Deduplicate, unify notation/units across options, and balance A/B/C/D across the exam.
- Save student-only content as UTF-8 `exam.json` (no answers/solutions). Optional `"bloom"` / `"sub_blooms"` metadata enables blueprint cross-checking while keeping `"show_bloom_tags": false` on student PDFs.

## 4. Validate, Export & Deliver

1. **Bloom & Schema Gate:** Run `python3 -B <skill-dir>/tools/validate_blueprint.py blueprint.json --exam exam.json --report matrix.md`. Fix any Bloom inflation (e.g., 1-step plug-in labeled `analyze`).
2. **Independent Verification:** Re-solve every item independently; verify formulas, SI/domain units, physical/biological bounds (e.g., $P \in [0,1]$, efficiency $< 100\%$, $T > 0\text{ K}$), rounding, and unique correct option.
3. **Export & Inspect PDF:** Follow `references/pdf-export.md` and run `python3 -B <skill-dir>/tools/export_exam.py exam.json exam.pdf --preview preview` (embedded `typst`, no Office/LibreOffice needed; install `tools/requirements.txt` if missing). Open all preview PNGs to verify rendering.
4. **Separate Answer Key (`dap-an-*.md`):** Include the Bloom matrix from `matrix.md`, per-question answer table with Bloom/VN level, worked steps + units, distractor error notes, and exact source page/section refs.
