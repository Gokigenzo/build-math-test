import json
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import math_omml  # noqa: E402

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


class TestSplitMathSegments(unittest.TestCase):
    def test_inline_and_display_delimiters(self):
        self.assertEqual(
            math_omml.split_math_segments(r"Tính \(f(2)\) với $x = 1$."),
            [("text", "Tính "), ("inline", "f(2)"), ("text", " với "), ("inline", "x = 1"), ("text", ".")],
        )
        self.assertEqual(
            math_omml.split_math_segments(r"Xét $$x^2 + 1 = 0$$ và \[y = 2\]."),
            [("text", "Xét "), ("display", "x^2 + 1 = 0"), ("text", " và "), ("display", "y = 2"), ("text", ".")],
        )

    def test_currency_and_escaped_dollars(self):
        self.assertEqual(
            math_omml.split_math_segments("Mua 2 hộp giá $5 và 3 hộp giá $10."),
            [("text", "Mua 2 hộp giá $5 và 3 hộp giá $10.")],
        )
        self.assertEqual(
            math_omml.split_math_segments(r"Giá là \$50 và $x = 2$."),
            [("text", "Giá là $50 và "), ("inline", "x = 2"), ("text", ".")],
        )
        self.assertEqual(
            math_omml.split_math_segments("Cho $x = 2 là số nguyên."),
            [("text", "Cho $x = 2 là số nguyên.")],
        )


class TestLatexToOmml(unittest.TestCase):
    def test_common_math_constructs_strict(self):
        expressions = [
            r"\frac{1}{2}",
            r"\frac49",
            r"\begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}",
            r"\begin{cases} x^2 & \text{nếu } x \ge 0 \\ -x & \text{nếu } x < 0 \end{cases}",
            r"\begin{aligned} x + y &= 3 \\ 2x - y &= 0 \end{aligned}",
            r"\int_{-1}^{1} f(t)g(t)\,dt",
            r"\lim_{n \to \infty} \sum_{k=1}^{n} \frac{1}{k^2}",
            r"\sqrt[3]{x^2 + 1}",
            r"\text{với mọi } x \in \mathbb{R}",
            r"x \not\in A",
            r"a \not= b",
            r"A \not\subset B",
            r"\cancel{x+1}",
            r"\bcancel{2}",
            r"\xcancel{y}",
            r"\overleftrightarrow{AB}",
            r"\sum_{\substack{1 \le i \le n \\ i \ne j}} a_i",
            r"1{,}7",
        ]
        for tex in expressions:
            with self.subTest(tex=tex):
                el = math_omml.latex_to_omml(tex, strict=True)
                self.assertEqual(etree.QName(el).localname, "oMath")
                self.assertGreater(len(el), 0)

    def test_decimal_comma_is_normal_text_run(self):
        el = math_omml.latex_to_omml("1{,}7", strict=True)
        runs = el.findall(f"{{{M_NS}}}r")
        self.assertEqual(len(runs), 3)
        comma_run = runs[1]
        self.assertEqual(comma_run.findtext(f"{{{M_NS}}}t"), ",")
        self.assertIsNotNone(comma_run.find(f"{{{M_NS}}}rPr/{{{M_NS}}}nor"))

    def test_cancel_borderbox_properties(self):
        el = math_omml.latex_to_omml(r"\xcancel{y}", strict=True)
        bbox = el.find(f"{{{M_NS}}}borderBox")
        self.assertIsNotNone(bbox)
        bpr = bbox.find(f"{{{M_NS}}}borderBoxPr")
        self.assertIsNotNone(bpr)
        self.assertIsNotNone(bpr.find(f"{{{M_NS}}}strikeBLTR"))
        self.assertIsNotNone(bpr.find(f"{{{M_NS}}}strikeTLBR"))

    def test_strict_errors(self):
        with self.assertRaises(math_omml.LatexParseError):
            math_omml.latex_to_omml(r"\unknowncmd{x}", strict=True)
        with self.assertRaises(math_omml.LatexParseError):
            math_omml.latex_to_omml(r"\frac{1}{2", strict=True)


class TestLatexToStyledRuns(unittest.TestCase):
    def test_styled_runs_mapping(self):
        self.assertEqual(math_omml.latex_to_styled_runs("x_i"), [("x", True, None), ("i", True, "sub")])
        self.assertEqual(math_omml.latex_to_styled_runs(r"\frac{1}{2}"), [("1/2", False, None)])
        self.assertEqual(math_omml.latex_to_styled_runs(r"\sqrt[3]{27}"), [("3", False, "sup"), ("√27", False, None)])
        self.assertEqual(math_omml.latex_to_styled_runs("x^2 + 1"), [("x", True, None), ("2", False, "sup"), ("+1", False, None)])
        self.assertEqual(math_omml.latex_to_styled_runs(r"-\infty"), [("−∞", False, None)])
        self.assertEqual(math_omml.latex_to_styled_runs(r"\mathbb{R}"), [("ℝ", False, None)])
        self.assertEqual(math_omml.latex_to_styled_runs(r"\bar{x}"), [("x\u0304", True, None)])
        self.assertEqual(math_omml.latex_to_styled_runs(r"x \not\in A"), [("x", True, None), ("∉", False, None), ("A", True, None)])
        self.assertEqual(math_omml.latex_to_styled_runs(r"1{,}7"), [("1,7", False, None)])


class TestMathOmmlCLI(unittest.TestCase):
    def test_cli_check_and_docx(self):
        script = str(TOOLS_DIR / "math_omml.py")
        check = subprocess.run(
            [sys.executable, "-B", script, r"\frac{1}{2}", "--check", "--strict"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(check.returncode, 0, check.stderr)
        status = json.loads(check.stdout)
        self.assertTrue(status["ok"])
        self.assertEqual(status["tag"], "oMath")

        with TemporaryDirectory() as tmp:
            out_docx = Path(tmp) / "formula.docx"
            res = subprocess.run(
                [sys.executable, "-B", script, r"\int_0^1 x\,dx", "--display", "--docx", str(out_docx)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(out_docx.is_file())
            with zipfile.ZipFile(out_docx) as zf:
                doc_xml = etree.fromstring(zf.read("word/document.xml"))
            self.assertGreater(len(doc_xml.findall(f".//{{{M_NS}}}oMath")), 0)
            self.assertGreater(len(doc_xml.findall(f".//{{{M_NS}}}oMathPara")), 0)


if __name__ == "__main__":
    unittest.main()
