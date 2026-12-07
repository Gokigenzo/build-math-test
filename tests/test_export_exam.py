import copy
import json
import struct
import subprocess
import sys
import unittest
import zipfile
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import export_exam  # noqa: E402

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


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
    def test_valid_practice_and_thpt(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            export_exam.validate_exam(_minimal_practice_exam(), base)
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
                    ("negative_minutes", {**_minimal_practice_exam(), "minutes": -10}),
                    ("zero_minutes", {**_minimal_practice_exam(), "minutes": 0}),
                    ("bool_minutes", {**_minimal_practice_exam(), "minutes": True}),
                    ("missing_subject", {"profile": "practice", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a"}]}]}),
                    ("invalid_part_type", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "essay", "questions": [{"text": "a"}]}]}),
                    ("null_text", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": None}]}]}),
                    ("empty_text", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "   "}]}]}),
                    ("choice_3_options", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "choice", "questions": [{"text": "a", "options": ["1", "2", "3"]}]}]}),
                    ("true_false_3_options", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "true_false", "questions": [{"text": "a", "options": ["1", "2", "3"]}]}]}),
                    ("short_with_options", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "options": ["1"]}]}]}),
                    ("written_with_options", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "written", "questions": [{"text": "a", "options": ["1"]}]}]}),
                    ("ragged_table", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "table": [["1", "2"], ["3"]]}]}]}),
                    ("numeric_table", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "table": [["x", 1]]}]}]}),
                    ("empty_table", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "table": [[]]}]}]}),
                    ("orphan_after_table", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "after_table": "b"}]}]}),
                    ("orphan_image_width", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image_width_mm": 50}]}]}),
                    ("orphan_image_caption", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image_caption": "Hình 1"}]}]}),
                    ("out_of_range_image_width", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image": "ok.png", "image_width_mm": 300}]}]}),
                    ("path_traversal_image", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image": f"../{outside.name}"}]}]}),
                    ("missing_image", {"profile": "practice", "subject": "Toán", "minutes": 15, "parts": [{"type": "short", "questions": [{"text": "a", "image": "missing.png"}]}]}),
                    ("thpt_wrong_minutes", {**_thpt_mock_exam(), "minutes": 60}),
                    ("thpt_wrong_parts", {**_thpt_mock_exam(), "parts": _thpt_mock_exam()["parts"][:2]}),
                ]
                for label, payload in bad_cases:
                    with self.subTest(case=label):
                        with self.assertRaises(ValueError):
                            export_exam.validate_exam(payload, base)
            finally:
                if outside.exists():
                    outside.unlink()


class TestCreateExamDocx(unittest.TestCase):
    def test_docx_styles_options_tables_display_and_images(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            _make_png(base / "fig.png", width=240, height=120)
            exam = {
                "profile": "practice",
                "title": "ĐỀ KIỂM TRA",
                "subject": "Toán",
                "minutes": 30,
                "code": "0202",
                "instructions": "Quy ước chung.",
                "parts": [
                    {
                        "type": "choice",
                        "instruction": "Chọn đáp án đúng với $x \\in \\mathbb{R}$.",
                        "questions": [
                            {"text": "Câu ngắn", "options": ["$1$", "$2$", "$3$", "$4$"]},
                            {
                                "text": "Câu phân số",
                                "options": [
                                    r"$\frac{1}{2}$",
                                    r"$\frac{1}{3}$",
                                    r"$\frac{1}{4}$",
                                    r"$\frac{1}{5}$",
                                ],
                            },
                            {
                                "text": "Câu dài",
                                "options": [
                                    "Hàm số đồng biến trên khoảng $(0; +\\infty)$ và nghịch biến trên $(-\\infty; 0)$.",
                                    "Hàm số nghịch biến trên khoảng $(0; +\\infty)$ và đồng biến trên $(-\\infty; 0)$.",
                                    "Hàm số đạt cực đại tại điểm $x = 1$ với giá trị $y = 5$.",
                                    "Đồ thị hàm số không có đường tiệm cận đứng hay ngang.",
                                ],
                            },
                        ],
                    },
                    {
                        "type": "true_false",
                        "questions": [
                            {
                                "text": "Xét $$f(x) = \\begin{cases} x^2 & x \\ge 0 \\\\ -x & x < 0 \\end{cases}$$",
                                "image": "fig.png",
                                "image_width_mm": 55,
                                "image_caption": "Hình $1$. Đồ thị minh họa",
                                "options": ["$f(0)=0$", "$f(1)=1$", "$f(-1)=1$", "$f(2)=4$"],
                            }
                        ],
                    },
                    {
                        "type": "written",
                        "questions": [
                            {
                                "text": "Điền bảng:",
                                "table": [["Biến", "Giá trị"], ["$x_1$", "$2$"]],
                            }
                        ],
                    },
                ],
            }

            docx_omml = base / "exam_omml.docx"
            export_exam.create_exam(copy.deepcopy(exam), base, docx_omml, table_math_mode="omml")
            with zipfile.ZipFile(docx_omml) as zf:
                styles_root = etree.fromstring(zf.read("word/styles.xml"))
                doc_root = etree.fromstring(zf.read("word/document.xml"))

            # Heading1 font without *Theme attributes & szCs == 24
            h1 = next(st for st in styles_root.findall(f"{{{W_NS}}}style") if st.attrib.get(f"{{{W_NS}}}styleId") == "Heading1")
            rfonts = h1.find(f".//{{{W_NS}}}rFonts")
            self.assertEqual(rfonts.attrib.get(f"{{{W_NS}}}ascii"), "Times New Roman")
            self.assertFalse(any("theme" in k.lower() for k in rfonts.attrib))
            self.assertEqual(h1.find(f".//{{{W_NS}}}szCs").attrib.get(f"{{{W_NS}}}val"), "24")

            # Framed code box + data table = 2 tables; data table keeps OMML
            tables = doc_root.findall(f".//{{{W_NS}}}tbl")
            self.assertEqual(len(tables), 2)
            self.assertIsNotNone(tables[0].find(f".//{{{W_NS}}}tblBorders"))
            self.assertGreater(len(tables[1].findall(f".//{{{M_NS}}}oMath")), 0)

            # Trailing table last row has keepNext before —— HẾT ——
            last_row = tables[1].findall(f"{{{W_NS}}}tr")[-1]
            self.assertGreater(len(last_row.findall(f".//{{{W_NS}}}keepNext")), 0)

            # Display math uses oMathPara
            self.assertEqual(len(doc_root.findall(f".//{{{M_NS}}}oMathPara")), 1)

            # part["instruction"] has <m:oMath>
            paras = doc_root.findall(f".//{{{W_NS}}}p")
            instr_paras = [p for p in paras if "Chọn đáp án đúng với" in "".join(p.itertext())]
            self.assertEqual(len(instr_paras), 1)
            self.assertGreater(len(instr_paras[0].findall(f".//{{{M_NS}}}oMath")), 0)

            # Tab stop counts for 4-col, 2-col, 1-col choice options
            tab_counts = [
                len(p.findall(f".//{{{W_NS}}}tabs/{{{W_NS}}}tab"))
                for p in paras
                if any(t.startswith(("A. ", "C. ")) for t in p.itertext())
            ]
            # Câu ngắn: 1 row with 3 tabs; Câu phân số: 2 rows each with 1 tab; Câu dài: 0 tabs
            self.assertIn(3, tab_counts)
            self.assertEqual(tab_counts.count(1), 2)

            # table_math_mode="runs" puts zero <m:oMath> in data table
            docx_runs = base / "exam_runs.docx"
            export_exam.create_exam(copy.deepcopy(exam), base, docx_runs, table_math_mode="runs")
            with zipfile.ZipFile(docx_runs) as zf:
                doc_runs_root = etree.fromstring(zf.read("word/document.xml"))
            data_table_runs = doc_runs_root.findall(f".//{{{W_NS}}}tbl")[1]
            self.assertEqual(len(data_table_runs.findall(f".//{{{M_NS}}}oMath")), 0)
            self.assertGreater(len(data_table_runs.findall(f".//{{{W_NS}}}vertAlign")), 0)

    def test_choose_option_columns(self):
        self.assertEqual(export_exam.choose_option_columns("choice", ["$1$", "$2$", "$3$", "$4$"]), 4)
        self.assertEqual(
            export_exam.choose_option_columns("choice", [r"$\frac{1}{2}$", r"$\frac{1}{3}$", r"$\frac{1}{4}$", r"$\frac{1}{5}$"]),
            2,
        )
        self.assertEqual(export_exam.choose_option_columns("true_false", ["$1$", "$2$", "$3$", "$4$"]), 1)

    def test_resolve_renderer_paths(self):
        with TemporaryDirectory() as tmp:
            fake_go = Path(tmp) / "genoffice"
            fake_lo = Path(tmp) / "soffice"
            fake_go.write_text("#!/bin/sh\n", encoding="utf-8")
            fake_lo.write_text("#!/bin/sh\n", encoding="utf-8")
            self.assertEqual(export_exam.resolve_renderer(str(fake_go)), ("genoffice", str(fake_go)))
            self.assertEqual(export_exam.resolve_renderer(str(fake_lo)), ("libreoffice", str(fake_lo)))
        with self.assertRaises(ValueError):
            export_exam.resolve_renderer("/nonexistent/renderer-binary")


@unittest.skipUnless(
    export_exam.find_genoffice() or export_exam.find_libreoffice(),
    "No local PDF renderer (GenOffice/LibreOffice) available",
)
class TestPdfIntegration(unittest.TestCase):
    def test_export_sample_and_rich_pdf(self):
        script = str(TOOLS_DIR / "export_exam.py")
        with TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            ch3_pdf = out_dir / "ch3.pdf"
            ch3_prev = out_dir / "ch3-prev"
            res = subprocess.run(
                [sys.executable, "-B", script, str(ROOT / "test-chuong-3/de-chuong-3.json"), str(ch3_pdf), "--preview", str(ch3_prev)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(ch3_pdf.is_file())
            self.assertEqual(len(list(ch3_prev.glob("page-*.png"))), 2)

            _make_png(out_dir / "fig.png", width=160, height=80)
            rich = {
                "profile": "practice",
                "subject": "Toán cao cấp",
                "minutes": 30,
                "code": "0909",
                "parts": [
                    {
                        "type": "choice",
                        "instruction": "Chọn đáp án với $x \\in \\mathbb{R}$.",
                        "questions": [
                            {
                                "text": "Cho bảng và hình:",
                                "table": [["Giá trị $x_i$", "$1$", "$2$"], ["Tần số $n_i$", "$4$", "$5$"]],
                                "after_table": "Quan sát hình:",
                                "image": "fig.png",
                                "image_width_mm": 45,
                                "image_caption": "Hình $1$. Dữ liệu mẫu",
                                "options": ["$1{,}7$", "$1{,}8$", "$2{,}0$", "$2{,}1$"],
                            }
                        ],
                    }
                ],
            }
            rich_json = out_dir / "rich.json"
            rich_pdf = out_dir / "rich.pdf"
            rich_json.write_text(json.dumps(rich, ensure_ascii=False), encoding="utf-8")
            res2 = subprocess.run(
                [sys.executable, "-B", script, str(rich_json), str(rich_pdf)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res2.returncode, 0, res2.stderr)
            with pymupdf.open(rich_pdf) as pdf_doc:
                text = "\n".join(p.get_text() for p in pdf_doc)
            self.assertIn("0909", text)
            self.assertIn("Hình", text)
            self.assertIn("HẾT", text)


if __name__ == "__main__":
    unittest.main()
