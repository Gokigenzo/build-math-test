import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import bloom_taxonomy  # noqa: E402
import validate_blueprint  # noqa: E402


def _sample_blueprint():
    return {
        "profile": "practice",
        "title": "Đề luyện Chương 2 — Khí lí tưởng",
        "subject": "Vật lí",
        "minutes": 30,
        "bloom_scale": "both",
        "target_distribution": {
            "bloom6": {
                "remember": 1,
                "understand": 1,
                "apply": 1,
                "analyze": 1,
                "evaluate": 1,
                "create": 0,
            },
            "vn4": {"NB": 1, "TH": 1, "VD": 2, "VDC": 1},
        },
        "parts": [
            {
                "type": "choice",
                "slots": [
                    {
                        "topic": "Định luật Boyle",
                        "bloom": "remember",
                        "vn_level": "NB",
                        "objective": "Nhận diện biểu thức quá trình đẳng nhiệt",
                        "source_ref": "§2.1, tr. 32",
                    },
                    {
                        "topic": "Thang nhiệt độ Kelvin",
                        "bloom": "understand",
                        "vn_level": "TH",
                        "objective": "Đổi nhiệt độ từ °C sang K và giải thích ý nghĩa",
                        "source_ref": "§2.2, tr. 35",
                    },
                    {
                        "topic": "Phương trình trạng thái khí lí tưởng",
                        "bloom": "apply",
                        "vn_level": "VD",
                        "context": "Áp suất lốp ô tô thay đổi khi xe chạy đường dài vào mùa hè",
                        "objective": "Tính áp suất mới theo nhiệt độ tuyệt đối",
                        "source_ref": "§2.3, tr. 40",
                    },
                ],
            },
            {
                "type": "true_false",
                "slots": [
                    {
                        "topic": "Chu trình nhiệt động trên đồ thị p-V",
                        "bloom": "analyze",
                        "vn_level": "VD",
                        "sub_blooms": ["remember", "understand", "apply", "evaluate"],
                        "context": "Phân tích chu trình làm việc của động cơ nhiệt thực nghiệm",
                        "source_ref": "§2.4, tr. 44",
                    }
                ],
            },
            {
                "type": "short",
                "slots": [
                    {
                        "topic": "An toàn bình khí nén",
                        "bloom": "evaluate",
                        "vn_level": "VDC",
                        "vdc_type": "creative_method",
                        "context": "Đánh giá nhiệt độ tối đa cho phép trước khi van an toàn bình khí nén mở",
                        "objective": "Tính ngưỡng nhiệt độ và kết luận an toàn vận hành",
                        "source_ref": "§2.3–2.4, tr. 41–45",
                    }
                ],
            },
        ],
    }


def _matching_exam():
    return {
        "profile": "practice",
        "subject": "Vật lí",
        "minutes": 30,
        "parts": [
            {
                "type": "choice",
                "questions": [
                    {"text": "Câu 1", "bloom": "remember", "options": ["A", "B", "C", "D"]},
                    {"text": "Câu 2", "bloom": "understand", "options": ["A", "B", "C", "D"]},
                    {"text": "Câu 3", "bloom": "apply", "options": ["A", "B", "C", "D"]},
                ],
            },
            {
                "type": "true_false",
                "questions": [
                    {
                        "text": "Câu 1 Phần II",
                        "bloom": "analyze",
                        "sub_blooms": ["remember", "understand", "apply", "evaluate"],
                        "options": ["a", "b", "c", "d"],
                    }
                ],
            },
            {
                "type": "short",
                "questions": [
                    {"text": "Câu 1 Phần III", "bloom": "evaluate"},
                ],
            },
        ],
    }


class TestBloomTaxonomy(unittest.TestCase):
    def test_mapping_and_formatting(self):
        self.assertEqual(bloom_taxonomy.BLOOM_TO_VN["remember"], "NB")
        self.assertEqual(bloom_taxonomy.BLOOM_TO_VN["understand"], "TH")
        self.assertEqual(bloom_taxonomy.BLOOM_TO_VN["apply"], "VD")
        self.assertEqual(bloom_taxonomy.BLOOM_TO_VN["analyze"], "VD")
        self.assertEqual(bloom_taxonomy.BLOOM_TO_VN["evaluate"], "VDC")
        self.assertEqual(bloom_taxonomy.BLOOM_TO_VN["create"], "VDC")

        self.assertEqual(bloom_taxonomy.format_bloom_tag("understand", "vn4"), "[TH]")
        self.assertEqual(bloom_taxonomy.format_bloom_tag("analyze", "bloom6"), "[Phân tích]")
        self.assertEqual(bloom_taxonomy.format_bloom_tag("evaluate", "both"), "[VDC · Đánh giá]")

    def test_non_decreasing_check(self):
        self.assertTrue(
            bloom_taxonomy.is_non_decreasing_blooms(["remember", "understand", "apply", "evaluate"])
        )
        self.assertFalse(
            bloom_taxonomy.is_non_decreasing_blooms(["apply", "remember", "understand", "evaluate"])
        )


class TestValidateBlueprint(unittest.TestCase):
    def test_valid_practice_blueprint_no_warnings(self):
        warnings = validate_blueprint.validate_blueprint(_sample_blueprint())
        self.assertEqual(warnings, [])

    def test_warnings_for_non_monotonic_sub_blooms_and_missing_vdc_context(self):
        bp = _sample_blueprint()
        bp["parts"][1]["slots"][0]["sub_blooms"] = ["evaluate", "apply", "understand", "remember"]
        del bp["parts"][2]["slots"][0]["context"]
        del bp["parts"][2]["slots"][0]["vdc_type"]
        warnings = validate_blueprint.validate_blueprint(bp)
        self.assertEqual(len(warnings), 3)
        self.assertTrue(any("sub_blooms" in w for w in warnings))
        self.assertTrue(any("context" in w for w in warnings))
        self.assertTrue(any("vdc_type" in w for w in warnings))

    def test_invalid_blueprint_cases(self):
        bp_bad_vn = _sample_blueprint()
        bp_bad_vn["parts"][0]["slots"][0]["vn_level"] = "VDC"

        bp_bad_dist = _sample_blueprint()
        bp_bad_dist["target_distribution"]["vn4"]["NB"] = 2

        bp_sub_on_choice = _sample_blueprint()
        bp_sub_on_choice["parts"][0]["slots"][0]["sub_blooms"] = [
            "remember",
            "understand",
            "apply",
            "analyze",
        ]

        bp_bad_bloom = _sample_blueprint()
        bp_bad_bloom["parts"][0]["slots"][0]["bloom"] = "memorize"

        bp_bad_thpt = _sample_blueprint()
        bp_bad_thpt["profile"] = "thpt-math"

        bp_vdc_type_on_nb = _sample_blueprint()
        bp_vdc_type_on_nb["parts"][0]["slots"][0]["vdc_type"] = "computational"

        bp_invalid_vdc_type = _sample_blueprint()
        bp_invalid_vdc_type["parts"][2]["slots"][0]["vdc_type"] = "theory_only"

        for label, payload in [
            ("mismatched_vn_level", bp_bad_vn),
            ("mismatched_distribution", bp_bad_dist),
            ("sub_blooms_on_choice", bp_sub_on_choice),
            ("unknown_bloom", bp_bad_bloom),
            ("invalid_thpt_structure", bp_bad_thpt),
            ("vdc_type_on_non_vdc", bp_vdc_type_on_nb),
            ("invalid_vdc_type", bp_invalid_vdc_type),
        ]:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    validate_blueprint.validate_blueprint(payload)

    def test_cross_check_exam(self):
        bp = _sample_blueprint()
        exam = _matching_exam()
        validate_blueprint.cross_check_exam(bp, exam)

        # Mismatched bloom label
        bad_exam = _matching_exam()
        bad_exam["parts"][0]["questions"][0]["bloom"] = "apply"
        with self.assertRaises(ValueError):
            validate_blueprint.cross_check_exam(bp, bad_exam)

        # Mismatched question count
        short_exam = _matching_exam()
        short_exam["parts"][0]["questions"].pop()
        with self.assertRaises(ValueError):
            validate_blueprint.cross_check_exam(bp, short_exam)

    def test_cli_validation_and_markdown_report(self):
        script = str(TOOLS_DIR / "validate_blueprint.py")
        with TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            bp_path = out_dir / "blueprint.json"
            exam_path = out_dir / "exam.json"
            report_path = out_dir / "matrix.md"
            bp_path.write_text(json.dumps(_sample_blueprint(), ensure_ascii=False), encoding="utf-8")
            exam_path.write_text(json.dumps(_matching_exam(), ensure_ascii=False), encoding="utf-8")

            res = subprocess.run(
                [sys.executable, "-B", script, str(bp_path), "--exam", str(exam_path), "--report", str(report_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Blueprint hợp lệ", res.stdout)
            report = report_path.read_text(encoding="utf-8")
            self.assertIn("Ma trận đặc tả mức độ tư duy Bloom", report)
            self.assertIn("**VDC**", report)
            self.assertIn("An toàn bình khí nén", report)


if __name__ == "__main__":
    unittest.main()
