# Typst PDF Exam Export Reference

Compiles UTF-8 exam JSON directly to print-ready portrait A4 PDF via embedded `typst-py` (12 pt serif, 16–18 mm margins, MOET 2025 layout conventions — no Office/LibreOffice required).

## 1. Input JSON (`exam.json`)

Student-facing content only (never include answers/solutions). Full schema: [exam.schema.json](exam.schema.json).

```json
{
  "profile": "practice",
  "title": "ĐỀ LUYỆN TẬP HÀM SỐ",
  "subject": "Toán",
  "minutes": 15,
  "code": "0101",
  "parts": [
    {
      "type": "choice",
      "questions": [
        {"text": "Tính $f(2)$ với $f(x)=\\frac{x}{2}$.", "options": ["$1$", "$2$", "$3$", "$4$"]}
      ]
    }
  ]
}
```

- **Profiles:**
  - `practice`: 1–4 parts, `minutes >= 1`. Set `"masthead": true` for two-column MOET header (`ĐỀ MÔ PHỎNG | KỲ THI TỐT NGHIỆP THPT`).
  - `thpt-math`: fixed 90 min, 3 ordered parts — 12 `choice`, 4 `true_false` (4 items each), 6 `short`.
- **Part types:** `choice` (4 options; auto 4-col / 2×2 / 1-col grid), `true_false` (4 options `a..d`), `short` & `written` (no `options`). Optional `instruction` per part and `instructions` at exam level.
- **Rich question fields:**
  - `image`: relative path in JSON dir/subdir; optional `image_width_mm` (10–170 mm) and `image_caption` (kept unbreakable with image).
  - `table`: rectangular 2D string array (row 0 = header, math supported in cells); optional `after_table` prompt.
- **Math syntax:** Inline `$...$` / `\\(...\\)`, display `$$...$$` / `\\[...\\]` (double backslashes in JSON). Compiler: [math_typst.py](../tools/math_typst.py).
- **Optional Bloom metadata:** Per-question `"bloom"` (`remember`..`create`) and `"sub_blooms"` (4-item array for `true_false`) cross-check against [blueprint.schema.json](blueprint.schema.json). Hidden on PDF by default (`"show_bloom_tags": false`); enable via `"show_bloom_tags": true` + `"bloom_label_style": "vn4"|"bloom6"|"both"` or CLI `--show-bloom`.

## 2. CLI Commands

Run from repo/skill root (use a venv if system Python enforces PEP 668):

```bash
python3 -m pip install -r tools/requirements.txt
python3 -B tools/validate_blueprint.py blueprint.json --exam exam.json --report matrix.md
python3 -B tools/export_exam.py exam.json exam.pdf --preview preview
# Optional flags: --emit-typ exam.typ | --show-bloom --bloom-style both | --hide-bloom
python3 -B -m unittest discover -s tests -v
```

## 3. Visual QA Checklist

Open every PNG in `preview/` and verify: Vietnamese diacritics, math subscripts/fractions/symbols, images & tables, question & option counts, paper code, total page count, and `—— HẾT ——` end marker. Re-export from JSON after any edit.
