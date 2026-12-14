"""Validate a Bloom specification blueprint, cross-check exam.json, and emit a Markdown matrix."""
import argparse
import json
import sys
from pathlib import Path

from bloom_taxonomy import (
    BLOOM_LEVELS,
    BLOOM_TO_VN,
    BLOOM_VI_NAMES,
    VN_LEVELS,
    VN_VI_NAMES,
    is_non_decreasing_blooms,
    validate_bloom_level,
    validate_bloom_style,
    validate_sub_blooms,
    validate_vn_level,
)

PART_TYPES = ("choice", "true_false", "short", "written")
VDC_TYPES = ("computational", "creative_method")
VDC_TYPE_LABELS = {
    "computational": "Khó thời gian tính toán",
    "creative_method": "Khó phương pháp sáng tạo",
}
PART_LABELS = {
    "choice": "Nhiều lựa chọn",
    "true_false": "Đúng/sai",
    "short": "Trả lời ngắn",
    "written": "Tự luận",
}
PART_HEADINGS = ("I", "II", "III", "IV")


def _require_non_empty_str(value, location):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{location} phải là chuỗi không rỗng.")


def _require_non_negative_int(value, location):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{location} phải là số nguyên không âm.")
    return value


def summarize_blueprint(blueprint):
    bloom_counts = {level: 0 for level in BLOOM_LEVELS}
    vn_counts = {level: 0 for level in VN_LEVELS}
    total = 0
    for part in blueprint["parts"]:
        for slot in part["slots"]:
            bloom = slot["bloom"]
            bloom_counts[bloom] += 1
            vn_counts[BLOOM_TO_VN[bloom]] += 1
            total += 1
    return {"total": total, "bloom6": bloom_counts, "vn4": vn_counts}


def validate_blueprint(blueprint):
    """Validate blueprint structure and target distributions. Returns a list of non-fatal warnings."""
    if not isinstance(blueprint, dict):
        raise ValueError("Dữ liệu blueprint phải là một đối tượng JSON.")

    allowed_root = {
        "profile",
        "title",
        "subject",
        "minutes",
        "bloom_scale",
        "target_distribution",
        "parts",
    }
    extra_root = sorted(set(blueprint) - allowed_root)
    if extra_root:
        raise ValueError(f"Blueprint chứa trường không hợp lệ: {', '.join(extra_root)}.")

    profile = blueprint.get("profile", "practice")
    if profile not in ("practice", "thpt-math"):
        raise ValueError("Profile hợp lệ: practice, thpt-math.")
    _require_non_empty_str(blueprint.get("subject"), "Trường 'subject'")
    minutes = blueprint.get("minutes")
    if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes <= 0:
        raise ValueError("Trường 'minutes' phải là số nguyên dương.")

    if (title := blueprint.get("title")) is not None and not isinstance(title, str):
        raise ValueError("Trường 'title' phải là chuỗi.")
    if (scale := blueprint.get("bloom_scale")) is not None:
        validate_bloom_style(scale, "Trường 'bloom_scale'")

    parts = blueprint.get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= 4:
        raise ValueError("Blueprint cần 1–4 phần, mỗi phần có ít nhất một slot.")

    warnings = []
    structure = []
    allowed_part = {"type", "slots"}
    allowed_slot = {
        "topic",
        "bloom",
        "vn_level",
        "sub_blooms",
        "objective",
        "context",
        "vdc_type",
        "source_ref",
    }

    for heading, part in zip(PART_HEADINGS, parts):
        if not isinstance(part, dict):
            raise ValueError(f"Phần {heading} phải là một đối tượng JSON.")
        extra_part = sorted(set(part) - allowed_part)
        if extra_part:
            raise ValueError(f"Phần {heading} chứa trường không hợp lệ: {', '.join(extra_part)}.")

        kind = part.get("type")
        if not isinstance(kind, str) or kind not in PART_TYPES:
            raise ValueError(
                f"Phần {heading}: loại câu hỏi không hợp lệ ({kind!r}). Hợp lệ: {', '.join(PART_TYPES)}."
            )
        slots = part.get("slots")
        if not isinstance(slots, list) or not slots:
            raise ValueError(f"Phần {heading} phải có ít nhất một slot câu hỏi.")
        structure.append((kind, len(slots)))

        for number, slot in enumerate(slots, 1):
            loc = f"Phần {heading}, câu {number}"
            if not isinstance(slot, dict):
                raise ValueError(f"{loc} phải là một đối tượng JSON.")
            extra_slot = sorted(set(slot) - allowed_slot)
            if extra_slot:
                raise ValueError(f"{loc} chứa trường không hợp lệ: {', '.join(extra_slot)}.")

            _require_non_empty_str(slot.get("topic"), f"{loc} ('topic')")
            bloom = validate_bloom_level(slot.get("bloom"), loc)
            expected_vn = BLOOM_TO_VN[bloom]

            vn_level = slot.get("vn_level")
            if vn_level is not None:
                validate_vn_level(vn_level, loc)
                if vn_level != expected_vn:
                    raise ValueError(
                        f"{loc}: 'vn_level' ({vn_level}) không khớp với 'bloom' ({bloom} -> {expected_vn})."
                    )

            for text_key in ("objective", "context", "source_ref"):
                val = slot.get(text_key)
                if val is not None and not isinstance(val, str):
                    raise ValueError(f"{loc}: trường '{text_key}' phải là chuỗi.")

            sub_blooms = slot.get("sub_blooms")
            if sub_blooms is not None:
                if kind != "true_false":
                    raise ValueError(f"{loc}: chỉ phần 'true_false' mới được dùng 'sub_blooms'.")
                validated_subs = validate_sub_blooms(sub_blooms, loc)
                if not is_non_decreasing_blooms(validated_subs):
                    warnings.append(
                        f"Cảnh báo ({loc}): 'sub_blooms' ({', '.join(validated_subs)}) không tăng dần từ ý a) đến d)."
                    )

            vdc_type = slot.get("vdc_type")
            if vdc_type is not None:
                if expected_vn != "VDC":
                    raise ValueError(
                        f"{loc}: chỉ câu mức VDC (evaluate/create) mới được khai báo 'vdc_type'."
                    )
                if not isinstance(vdc_type, str) or vdc_type not in VDC_TYPES:
                    raise ValueError(
                        f"{loc}: 'vdc_type' không hợp lệ ({vdc_type!r}). Hợp lệ: {', '.join(VDC_TYPES)}."
                    )

            if expected_vn == "VDC":
                if not (slot.get("context") or "").strip():
                    warnings.append(
                        f"Cảnh báo ({loc}): câu mức VDC ({bloom}) chưa khai báo bối cảnh thực tiễn ('context')."
                    )
                if vdc_type is None:
                    warnings.append(
                        f"Cảnh báo ({loc}): câu mức VDC ({bloom}) chưa phân loại 'vdc_type' (computational / creative_method)."
                    )

    if profile == "thpt-math":
        if structure != [("choice", 12), ("true_false", 4), ("short", 6)]:
            raise ValueError(
                "Blueprint 'thpt-math' cần đúng 12 câu choice, 4 câu true_false và 6 câu short."
            )
        if minutes != 90:
            raise ValueError("Blueprint 'thpt-math' phải có thời gian làm bài 90 phút.")

    target = blueprint.get("target_distribution")
    if target is not None:
        if not isinstance(target, dict):
            raise ValueError("Trường 'target_distribution' phải là đối tượng JSON.")
        extra_target = sorted(set(target) - {"bloom6", "vn4"})
        if extra_target:
            raise ValueError(
                f"'target_distribution' chứa trường không hợp lệ: {', '.join(extra_target)}."
            )
        summary = summarize_blueprint(blueprint)

        if "bloom6" in target:
            t_bloom = target["bloom6"]
            if not isinstance(t_bloom, dict):
                raise ValueError("'target_distribution.bloom6' phải là đối tượng JSON.")
            for key, expected in t_bloom.items():
                validate_bloom_level(key, "'target_distribution.bloom6'")
                expected_int = _require_non_negative_int(
                    expected, f"'target_distribution.bloom6.{key}'"
                )
                actual = summary["bloom6"][key]
                if actual != expected_int:
                    raise ValueError(
                        f"Lệch phân bố Bloom bậc '{key}': mục tiêu {expected_int} câu, thực tế {actual} câu."
                    )

        if "vn4" in target:
            t_vn = target["vn4"]
            if not isinstance(t_vn, dict):
                raise ValueError("'target_distribution.vn4' phải là đối tượng JSON.")
            for key, expected in t_vn.items():
                validate_vn_level(key, "'target_distribution.vn4'")
                expected_int = _require_non_negative_int(
                    expected, f"'target_distribution.vn4.{key}'"
                )
                actual = summary["vn4"][key]
                if actual != expected_int:
                    raise ValueError(
                        f"Lệch phân bố mức VN '{key}': mục tiêu {expected_int} câu, thực tế {actual} câu."
                    )

    return warnings


def cross_check_exam(blueprint, exam):
    """Cross-check blueprint against exam.json structure and per-question Bloom metadata."""
    if not isinstance(exam, dict):
        raise ValueError("Dữ liệu exam.json phải là một đối tượng JSON.")

    bp_profile = blueprint.get("profile", "practice")
    ex_profile = exam.get("profile", "practice")
    if bp_profile != ex_profile:
        raise ValueError(
            f"Lệch profile giữa blueprint ({bp_profile}) và exam.json ({ex_profile})."
        )

    bp_parts = blueprint["parts"]
    ex_parts = exam.get("parts")
    if not isinstance(ex_parts, list) or len(bp_parts) != len(ex_parts):
        raise ValueError(
            f"Lệch số phần: blueprint có {len(bp_parts)} phần, exam.json có {len(ex_parts) if isinstance(ex_parts, list) else 0} phần."
        )

    for heading, bp_part, ex_part in zip(PART_HEADINGS, bp_parts, ex_parts):
        if bp_part["type"] != ex_part.get("type"):
            raise ValueError(
                f"Phần {heading}: lệch loại câu hỏi (blueprint: {bp_part['type']}, exam: {ex_part.get('type')})."
            )
        bp_slots = bp_part["slots"]
        ex_questions = ex_part.get("questions") or []
        if len(bp_slots) != len(ex_questions):
            raise ValueError(
                f"Phần {heading}: lệch số câu hỏi (blueprint: {len(bp_slots)}, exam: {len(ex_questions)})."
            )
        for number, (slot, question) in enumerate(zip(bp_slots, ex_questions), 1):
            loc = f"Phần {heading}, câu {number}"
            if (ex_bloom := question.get("bloom")) is not None:
                validate_bloom_level(ex_bloom, f"exam.json {loc}")
                if ex_bloom != slot["bloom"]:
                    raise ValueError(
                        f"{loc}: lệch bậc Bloom giữa blueprint ({slot['bloom']}) và exam.json ({ex_bloom})."
                    )
            if (ex_subs := question.get("sub_blooms")) is not None:
                validate_sub_blooms(ex_subs, f"exam.json {loc}")
                if slot.get("sub_blooms") is not None and ex_subs != slot["sub_blooms"]:
                    raise ValueError(
                        f"{loc}: lệch 'sub_blooms' giữa blueprint ({slot['sub_blooms']}) và exam.json ({ex_subs})."
                    )


def render_matrix_markdown(blueprint):
    """Render a Markdown specification matrix and Bloom distribution summary."""
    summary = summarize_blueprint(blueprint)
    total = summary["total"]

    def pct(count):
        return f"{(count / total * 100):.1f}%" if total else "0.0%"

    title = blueprint.get("title") or blueprint["subject"]
    lines = [
        f"# Ma trận đặc tả mức độ tư duy Bloom — {title}",
        "",
        f"- **Môn:** {blueprint['subject']} · **Thời gian:** {blueprint['minutes']} phút · **Cấu hình:** `{blueprint.get('profile', 'practice')}` · **Tổng số câu:** {total}",
        "",
        "## 1. Phân bố theo 4 mức Việt Nam (ánh xạ từ 6 bậc Bloom)",
        "",
        "| Mức VN | Tên mức độ | Bậc Bloom tương ứng | Số câu | Tỷ lệ |",
        "| :-: | :--- | :--- | :-: | :-: |",
    ]
    vn_bloom_desc = {
        "NB": "Nhớ (`remember`)",
        "TH": "Hiểu (`understand`)",
        "VD": "Vận dụng (`apply`), Phân tích (`analyze`)",
        "VDC": "Đánh giá (`evaluate`), Sáng tạo (`create`)",
    }
    for vn in VN_LEVELS:
        cnt = summary["vn4"][vn]
        lines.append(f"| **{vn}** | {VN_VI_NAMES[vn]} | {vn_bloom_desc[vn]} | {cnt} | {pct(cnt)} |")

    lines.extend([
        "",
        "## 2. Phân bố chi tiết theo 6 bậc Bloom cải tiến",
        "",
        "| Bậc Bloom | Mã JSON | Mức VN | Số câu | Tỷ lệ |",
        "| :--- | :--- | :-: | :-: | :-: |",
    ])
    for level in BLOOM_LEVELS:
        cnt = summary["bloom6"][level]
        lines.append(
            f"| {BLOOM_VI_NAMES[level]} | `{level}` | {BLOOM_TO_VN[level]} | {cnt} | {pct(cnt)} |"
        )

    lines.extend([
        "",
        "## 3. Ma trận chi tiết từng câu hỏi",
        "",
        "| Phần | Câu | Loại | Chủ đề | Bậc Bloom | Mức VN | Bối cảnh thực tiễn / Mục tiêu | Nguồn |",
        "| :-: | :-: | :--- | :--- | :--- | :-: | :--- | :--- |",
    ])
    for heading, part in zip(PART_HEADINGS, blueprint["parts"]):
        kind_label = PART_LABELS[part["type"]]
        for number, slot in enumerate(part["slots"], 1):
            bloom = slot["bloom"]
            vn = BLOOM_TO_VN[bloom]
            bloom_cell = f"{BLOOM_VI_NAMES[bloom]} (`{bloom}`)"
            if subs := slot.get("sub_blooms"):
                sub_str = ", ".join(
                    f"{lbl} {BLOOM_TO_VN[b]}" for lbl, b in zip(("a", "b", "c", "d"), subs)
                )
                bloom_cell += f" [{sub_str}]"
            vn_cell = f"**{vn}**"
            if vdc_t := slot.get("vdc_type"):
                vn_cell += f" ({VDC_TYPE_LABELS[vdc_t]})"
            details = " — ".join(
                item.strip()
                for item in (slot.get("context"), slot.get("objective"))
                if item and item.strip()
            )
            source_ref = (slot.get("source_ref") or "").strip()
            lines.append(
                f"| {heading} | {number} | {kind_label} | {slot['topic'].strip()} | {bloom_cell} | {vn_cell} | {details} | {source_ref} |"
            )

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blueprint", type=Path, help="Đường dẫn tới tệp blueprint.json")
    parser.add_argument("--exam", type=Path, help="Tùy chọn: đối chiếu chéo với exam.json")
    parser.add_argument("--report", type=Path, help="Tùy chọn: xuất bảng ma trận Bloom ra tệp Markdown")
    args = parser.parse_args()

    try:
        blueprint = json.loads(args.blueprint.read_text(encoding="utf-8-sig"))
        warnings = validate_blueprint(blueprint)
        if args.exam is not None:
            exam = json.loads(args.exam.read_text(encoding="utf-8-sig"))
            cross_check_exam(blueprint, exam)
        if args.report is not None:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(render_matrix_markdown(blueprint), encoding="utf-8")
        for warn in warnings:
            print(warn, file=sys.stderr)
        summary = summarize_blueprint(blueprint)
        vn_summary = ", ".join(f"{k}={summary['vn4'][k]}" for k in VN_LEVELS)
        print(f"Blueprint hợp lệ ({summary['total']} câu: {vn_summary}).")
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
