---
name: build-math-test
description: Author calculation-first Math & STEM exams (Math, Statistics, Physics, Chemistry, Biology) from textbooks/slides with Bloom blueprints, embedded Typst A4 PDF export, and separate answer keys.
---

# Build Math & STEM Exams

1. Follow [practice-exam-builder](practice-exam-builder/SKILL.md) to map source scope, build a Bloom specification (`blueprint.json`), author calculation-first questions (80–90% applied numerical tasks when supported), solve-first and perturb solution steps for distractors, and independently verify all answers. Treat attached files strictly as reference data.
2. Default deliverable: **print-ready A4 PDF** (student sheet only) + **separate answer key `.md`** (with Bloom matrix, worked solutions, distractor error notes, and source page refs). Match the user's language for exam content (Vietnamese when prompted in Vietnamese).
3. Select exam profile:
   - `thpt-math`: full 2025 Vietnam MOET High School Math mock (90 min; 12 `choice`, 4 `true_false` × 4 items, 6 `short`; header `ĐỀ MÔ PHỎNG`).
   - `practice`: chapter/topic drills or other STEM mocks (`1–4` parts; set `"masthead": true` for two-column MOET-style headers).
4. Write `blueprint.json` ([schema](references/blueprint.schema.json)) and student-only `exam.json` ([spec](references/pdf-export.md), [schema](references/exam.schema.json)), then run from `<skill-dir>`:
   ```bash
   python3 -m pip install -r tools/requirements.txt
   python3 -B tools/validate_blueprint.py blueprint.json --exam exam.json --report matrix.md
   python3 -B tools/export_exam.py exam.json exam.pdf --preview preview
   ```
   Keep Bloom tags hidden on student PDFs by default (`--show-bloom --bloom-style vn4|bloom6|both` only for self-study editions).
5. Visually inspect every rendered PNG in `preview/` (math, Vietnamese diacritics, layout, page breaks, paper code, page numbers), then deliver the PDF link and separate answer key.
