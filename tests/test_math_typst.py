import json
import subprocess
import sys
import unittest
from pathlib import Path

import typst

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import math_typst  # noqa: E402


class TestSplitAndEscape(unittest.TestCase):
    def test_inline_and_display_delimiters(self):
        self.assertEqual(
            math_typst.split_math_segments(r"Tính \(f(2)\) với $x = 1$."),
            [("text", "Tính "), ("inline", "f(2)"), ("text", " với "), ("inline", "x = 1"), ("text", ".")],
        )
        self.assertEqual(
            math_typst.split_math_segments(r"Xét $$x^2 + 1 = 0$$ và \[y = 2\]."),
            [("text", "Xét "), ("display", "x^2 + 1 = 0"), ("text", " và "), ("display", "y = 2"), ("text", ".")],
        )

    def test_currency_and_escaped_dollars(self):
        self.assertEqual(
            math_typst.split_math_segments("Mua 2 hộp giá $5 và 3 hộp giá $10."),
            [("text", "Mua 2 hộp giá $5 và 3 hộp giá $10.")],
        )
        self.assertEqual(
            math_typst.split_math_segments(r"Giá là \$50 và $x = 2$."),
            [("text", "Giá là $50 và "), ("inline", "x = 2"), ("text", ".")],
        )

    def test_escape_typst_text(self):
        escaped = math_typst.escape_typst_text("Giá #1 *test* [ok] // chú thích")
        self.assertIn(r"\#", escaped)
        self.assertIn(r"\*", escaped)
        self.assertIn(r"\[", escaped)
        self.assertIn(r"\/\/", escaped)


class TestLatexToTypst(unittest.TestCase):
    def test_compile_comprehensive_expressions(self):
        expressions = [
            r"\frac{1}{2}",
            r"\frac49",
            r"\begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}",
            r"\begin{cases} x^2 + 1 & \text{nếu } x \ge 0 \\ -x & \text{nếu } x < 0 \end{cases}",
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
            r"27\,^\circ\text{C}",
            r"{}_{92}^{235}\text{U} + {}_0^1\text{n} \to {}_{58}^{140}\text{Ce} + {}_{40}^{94}\text{Zr} + 2\,{}_0^1\text{n} + 6\,{}_{-1}^0\text{e}",
            r"^4_2\text{He}",
            r"\overline{E}_{\text{đ}} = \frac{3}{2} k T",
            r"\sqrt{\overline{v^2}}",
            r"1\,\text{amu} = 931{,}5\,\text{MeV}/c^2",
            r"\left\{ x \in \mathbb{R} \middle| x^2 \le 4 \right\}",
            r"\boxed{E = mc^2}",
            r"pV = nRT",
        ]
        typst_lines = []
        for tex in expressions:
            with self.subTest(tex=tex):
                expr = math_typst.latex_to_typst(tex, strict=True)
                self.assertTrue(expr.strip())
                typst_lines.append(f"$ {expr} $")

        pdf = typst.compile("\n\n".join(typst_lines).encode("utf-8"))
        self.assertGreater(len(pdf), 1000)

    def test_tight_decimal_comma_and_degree(self):
        self.assertEqual(math_typst.latex_to_typst("1{,}7", strict=True), '1","7')
        self.assertEqual(math_typst.latex_to_typst(r"27\,^\circ\text{C}", strict=True), '27 thin degree"C"')
        self.assertEqual(math_typst.latex_to_typst(r"\text{MeV}/c^2", strict=True), '"MeV"\\/c^2')

    def test_strict_errors(self):
        with self.assertRaises(math_typst.LatexParseError):
            math_typst.latex_to_typst(r"\unknowncmd{x}", strict=True)
        with self.assertRaises(math_typst.LatexParseError):
            math_typst.latex_to_typst(r"\frac{1}{2", strict=True)
        with self.assertRaises(math_typst.LatexParseError):
            math_typst.latex_to_typst(r"\left( x", strict=True)


class TestMathTypstCLI(unittest.TestCase):
    def test_cli_check(self):
        script = str(TOOLS_DIR / "math_typst.py")
        res = subprocess.run(
            [sys.executable, "-B", script, r"\frac{1}{2}", "--check", "--strict"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["typst"], "$frac(1, 2)$")


if __name__ == "__main__":
    unittest.main()
