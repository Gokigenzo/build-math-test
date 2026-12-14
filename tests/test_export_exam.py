import json
import struct
import subprocess
import sys
import unittest
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import export_exam  # noqa: E402


def _make_png(path, width=120, height=60):
    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = b"".join(b"\x00" + b"\x20\x60\xc0" * width for _ in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


def _minimal_practice_exam():
    return {
        "profile": "practice",
        "subject": "Toán",
        "minutes": 15,
        "parts": [
            {
                "type": "short",
                "questions": [{"text": "Tính $1 + 1$."}],
            }
        ],
    }


def _thpt_mock_exam():
    return {
        "profile": "thpt-math",
        "subject": "Toán",
        "minutes": 90,
        "code": "0101",
        "parts": [
            {
                "type": "choice",
                "questions": [
                    {
                        "text": f"Cho hàm số $y = x^3 - {i}x + 1$. Giá trị $y'(1)$ bằng",
                        "options": [f"${3-i}$", f"${3+i}$", f"${i}$", f"${-i}$"],
                    }
                    for i in range(1, 13)
                ],
            },
            {
                "type": "true_false",
                "questions": [
                    {
                        "text": f"Cho hàm số $f(x) = \\frac{{x+{i}}}{{x-1}}$ trên $\\mathbb{{R}} \\setminus \\{{1\\}}$.",
                        "options": [
                            f"$f(0) = -{i}$.",
                            r"$\lim_{x \to +\infty} f(x) = 1$.",
                            f"$f'(x) = \\frac{{-1-{i}}}{{(x-1)^2}}$.",
                            "Đồ thị có tiệm cận đứng $x = 1$.",
                        ],
                    }
                    for i in range(1, 5)
                ],
            },
            {
                "type": "short",
                "questions": [
                    {"text": f"Tính tích phân $I_{i} = \\int_0^{i} (2x + 1)\\,dx$."}
                    for i in range(1, 7)
                ],
            },
        ],
    }


class TestValidateExam(unittest.TestCase):
    def test_valid_practice_masthead_and_thpt(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            export_exam.validate_exam({**_minimal_practice_exam(), "masthead": True}, base)
            export_exam.validate_exam(_thpt_mock_exam(), base)

    def test_invalid_cases(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            _make_png(base / "ok.png")
            outside = base.parent / "outside.png"
            _make_png(outside)
            try:
                bad_cases = [
                    ("invalid_profile", {**_minimal_practice_exam(), "profile": "unknown"}),
                    ("invalid_masthead", {**_minimal_practice_exam(), "masthead": "yes"}),
                    ("negative_minutes", {**_minimal_practice_exam(), "minutes": -10}),
                    ("zero_minutes", {**_minimal_practice_exam(), "minutes": 0}),
                    ("bool_minutes", {**_minimal_practice_exam(), "minutes": True}),
                    ("missing_subject", {"profile": "practice", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a"}]}]}),
                    ("invalid_part_type", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "essay", "questions": [{"text": "a"}]}]}),
                    ("null_text", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": None}]}]}),
                    ("empty_text", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "   "}]}]}),
                    ("choice_3_options", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "choice", "questions": [{"text": "a", "options": ["1", "2", "3"]}]}]}),
                    ("short_with_options", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "options": ["1"]}]}]}),
                    ("ragged_table", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "table": [["1", "2"], ["3"]]}]}]}),
                    ("numeric_table", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "table": [["x", 1]]}]}]}),
                    ("orphan_after_table", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "after_table": "b"}]}]}),
                    ("orphan_image_width", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image_width_mm": 50}]}]}),
                    ("orphan_image_caption", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image_caption": "Hình 1"}]}]}),
                    ("out_of_range_image_width", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image": "ok.png", "image_width_mm": 300}]}]}),
                    ("path_traversal_image", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image": f"../{outside.name}"}]}]}),
                    ("missing_image", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image": "missing.png"}]}]}),
                    ("thpt_wrong_minutes", {**_thpt_mock_exam(), "minutes": 60}),
                    ("thpt_wrong_parts", {**_thpt_mock_exam(), "parts": _thpt_mock_exam()["parts"][:2]}),
                    ("invalid_show_bloom_tags", {**_minimal_practice_exam(), "show_bloom_tags": "true"}),
                    ("invalid_bloom_style", {**_minimal_practice_exam(), "bloom_label_style": "numeric"}),
                    ("invalid_question_bloom", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "bloom": "hard"}]}]}),
                    ("sub_blooms_on_short", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "sub_blooms": ["remember", "understand", "apply", "analyze"]}]}]}),
                ]
                for label, payload in bad_cases:
                    with self.subTest(case=label):
                        with self.assertRaises(ValueError):
                            export_exam.validate_exam(payload, base)
            finally:
                if outside.exists():
                    outside.unlink()


class TestBuildTypstSource(unittest.TestCase):
    def test_typst_markup_generation_and_columns(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            _make_png(base / "fig.png", width=240, height=120)
            exam = {
                "profile": "practice",
                "masthead": True,
                "title": "CHƯƠNG TEST",
                "subject": "Vật lí",
                "minutes": 50,
                "code": "0401",
                "parts": [
                    {
                        "type": "choice",
                        "instruction": "Chọn đáp án đúng với $x \\in \\mathbb{R}$.",
                        "questions": [
                            {"text": "Ngắn", "options": ["$1$", "$2$", "$3$", "$4$"]},
                            {"text": "Phân số", "options": [r"$\frac{1}{2}$", r"$\frac{1}{3}$", r"$\frac{1}{4}$", r"$\frac{1}{5}$"]},
                        ],
                    },
                    {
                        "type": "true_false",
                        "questions": [
                            {
                                "text": "Xét $$f(x) = \\begin{cases} x^2 & x \\ge 0 \\\\ -x & x < 0 \\end{cases}$$",
                                "table": [["$x$", "$1$"], ["$y$", "$2$"]],
                                "image": "fig.png",
                                "image_width_mm": 55,
                                "image_caption": "Hình $1$. Minh họa",
                                "options": ["$a$", "$b$", "$c$", "$d$"],
                            }
                        ],
                    },
                ],
            }
            src = export_exam.build_typst_source(exam, base)
            self.assertIn("*ĐỀ MÔ PHỎNG*", src)
            self.assertIn("*Mã đề: 0401*", src)
            self.assertIn("columns: (1fr, 1fr, 1fr, 1fr)", src)
            self.assertIn("columns: (1fr, 1fr)", src)
            self.assertIn("#table(", src)
            self.assertIn("width: 55.00mm", src)
            self.assertIn("Hình $1$. Minh họa", src)
            self.assertIn("Chọn đáp án đúng với $x in RR$.", src)
            self.assertIn("—— HẾT ——", src)


class TestTypstPdfEndToEnd(unittest.TestCase):
    def test_sample_rich_and_thpt_pdfs(self):
        script = str(TOOLS_DIR / "export_exam.py")
        with TemporaryDirectory() as tmp:
            out_dir = Path(tmp)

            # 1. Self-contained multi-part practice exam (choice + true_false + short)
            sample_exam = {
                "profile": "practice",
                "title": "ĐỀ LUYỆN TẬP",
                "subject": "Toán giải tích",
                "minutes": 35,
                "code": "0301",
                "parts": [
                    {
                        "type": "choice",
                        "questions": [
                            {
                                "text": "Tính tích phân $\\int_0^1 x^2\\,dx$.",
                                "options": ["$\\frac{1}{2}$", "$\\frac{1}{3}$", "$\\frac{1}{4}$", "$1$"],
                            }
                        ],
                    },
                    {
                        "type": "true_false",
                        "questions": [
                            {
                                "text": "Cho ma trận $A = \\begin{pmatrix} 1 & 2 \\\\ 2 & 4 \\end{pmatrix}$.",
                                "options": ["$\\det(A) = 0$", "$A$ đối xứng", "$\\operatorname{tr}(A) = 5$", "$A$ khả nghịch"],
                            }
                        ],
                    },
                    {
                        "type": "short",
                        "questions": [
                            {"text": "Tìm chuẩn Euclid $\\|v\\|_2$ của vectơ $v = (3, 4)$."}
                        ],
                    },
                ],
            }
            sample_json = out_dir / "sample.json"
            sample_json.write_text(json.dumps(sample_exam, ensure_ascii=False), encoding="utf-8")
            sample_pdf = out_dir / "sample.pdf"
            sample_prev = out_dir / "sample-prev"
            res = subprocess.run(
                [sys.executable, "-B", script, str(sample_json), str(sample_pdf), "--preview", str(sample_prev)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(sample_pdf.is_file())
            self.assertGreaterEqual(len(list(sample_prev.glob("page-*.png"))), 1)

            # 2. Rich practice exam (table math, display math, \cancel, image+caption, trailing table)
            _make_png(out_dir / "fig.png", width=160, height=80)
            rich = {
                "profile": "practice",
                "masthead": True,
                "subject": "Toán cao cấp",
                "minutes": 30,
                "code": "0909",
                "instructions": "Số thập phân $1{,}7$ và $\\cancel{x+1}$.",
                "parts": [
                    {
                        "type": "choice",
                        "instruction": "Chọn đáp án với $x \\in \\mathbb{R}$.",
                        "questions": [
                            {
                                "text": "Xét $$f(x) = \\begin{cases} x^2 + 1 & \\text{nếu } x \\ge 0 \\\\ -x & \\text{nếu } x < 0 \\end{cases}$$",
                                "image": "fig.png",
                                "image_width_mm": 45,
                                "image_caption": "Hình $1$. Dữ liệu mẫu",
                                "options": ["$1{,}7$", "$1{,}8$", "$2{,}0$", "$2{,}1$"],
                            }
                        ],
                    },
                    {
                        "type": "written",
                        "questions": [
                            {
                                "text": "Điền bảng sau:",
                                "table": [["Giá trị $x_i$", "$1$", "$\\frac{1}{2}$"], ["Tần số $n_i$", "$4$", "$5$"]],
                            }
                        ],
                    },
                ],
            }
            rich_json = out_dir / "rich.json"
            rich_pdf = out_dir / "rich.pdf"
            rich_typ = out_dir / "rich.typ"
            rich_json.write_text(json.dumps(rich, ensure_ascii=False), encoding="utf-8")
            res2 = subprocess.run(
                [sys.executable, "-B", script, str(rich_json), str(rich_pdf), "--emit-typ", str(rich_typ)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res2.returncode, 0, res2.stderr)
            self.assertTrue(rich_typ.is_file())
            with pymupdf.open(rich_pdf) as pdf_doc:
                text = "\n".join(p.get_text() for p in pdf_doc)
            self.assertIn("0909", text)
            self.assertIn("Hình", text)
            self.assertIn("HẾT", text)

            # 3. Full 22-question thpt-math mock
            thpt_json = out_dir / "thpt.json"
            thpt_pdf = out_dir / "thpt.pdf"
            thpt_json.write_text(json.dumps(_thpt_mock_exam(), ensure_ascii=False), encoding="utf-8")
            res3 = subprocess.run(
                [sys.executable, "-B", script, str(thpt_json), str(thpt_pdf)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res3.returncode, 0, res3.stderr)
            self.assertTrue(thpt_pdf.is_file())

            # 4. Non-PDF extension rejected cleanly
            bad_out = subprocess.run(
                [sys.executable, "-B", script, str(rich_json), str(out_dir / "out.docx")],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(bad_out.returncode, 2)

            # 5. Bloom tags hidden by default, shown via --show-bloom, overridden via --hide-bloom
            bloom_exam = {
                "profile": "practice",
                "subject": "Toán",
                "minutes": 20,
                "code": "0501",
                "parts": [
                    {
                        "type": "choice",
                        "questions": [
                            {
                                "text": "Tính $f(2)$ với $f(x) = 3x - 1$.",
                                "bloom": "understand",
                                "options": ["$4$", "$5$", "$6$", "$7$"],
                            }
                        ],
                    },
                    {
                        "type": "true_false",
                        "questions": [
                            {
                                "text": "Xét hàm số $g(x) = x^2$.",
                                "bloom": "analyze",
                                "sub_blooms": ["remember", "understand", "apply", "evaluate"],
                                "options": ["$g(0)=0$.", "$g(1)=1$.", "$g(-2)=4$.", "$g(x) \\ge 0$."],
                            }
                        ],
                    },
                ],
            }
            bloom_json = out_dir / "bloom.json"
            bloom_json.write_text(json.dumps(bloom_exam, ensure_ascii=False), encoding="utf-8")

            clean_pdf = out_dir / "bloom_clean.pdf"
            res_clean = subprocess.run(
                [sys.executable, "-B", script, str(bloom_json), str(clean_pdf)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_clean.returncode, 0, res_clean.stderr)
            with pymupdf.open(clean_pdf) as doc:
                clean_text = "\n".join(p.get_text() for p in doc)
            self.assertNotIn("[TH]", clean_text)
            self.assertNotIn("[VD]", clean_text)

            tagged_pdf = out_dir / "bloom_tagged.pdf"
            res_tagged = subprocess.run(
                [sys.executable, "-B", script, str(bloom_json), str(tagged_pdf), "--show-bloom", "--bloom-style", "both"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_tagged.returncode, 0, res_tagged.stderr)
            with pymupdf.open(tagged_pdf) as doc:
                tagged_text = "\n".join(p.get_text() for p in doc)
            self.assertIn("[TH · Hiểu]", tagged_text)
            self.assertIn("[VD · Phân tích]", tagged_text)
            self.assertIn("[VDC · Đánh giá]", tagged_text)

            # Explicit show_bloom_tags=True in JSON overridden by --hide-bloom
            bloom_exam["show_bloom_tags"] = True
            bloom_json.write_text(json.dumps(bloom_exam, ensure_ascii=False), encoding="utf-8")
            hidden_pdf = out_dir / "bloom_hidden.pdf"
            res_hidden = subprocess.run(
                [sys.executable, "-B", script, str(bloom_json), str(hidden_pdf), "--hide-bloom"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_hidden.returncode, 0, res_hidden.stderr)
            with pymupdf.open(hidden_pdf) as doc:
                hidden_text = "\n".join(p.get_text() for p in doc)
            self.assertNotIn("[TH]", hidden_text)
            self.assertNotIn("[VD]", hidden_text)


if __name__ == "__main__":
    unittest.main()
