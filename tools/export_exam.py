"""Create a printable practice exam PDF from UTF-8 JSON using Typst."""
import argparse
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
import typst

from bloom_taxonomy import (
    BLOOM_LABEL_STYLES,
    format_bloom_tag,
    validate_bloom_level,
    validate_bloom_style,
    validate_sub_blooms,
)
from math_typst import (
    approx_visual_length,
    escape_typst_text,
    render_inline_markup,
    split_math_segments,
)


FORMATS = {
    "choice": ("Trắc nghiệm nhiều lựa chọn", "Chọn một phương án cho mỗi câu."),
    "true_false": ("Trắc nghiệm đúng/sai", "Xác định đúng hoặc sai cho từng ý."),
    "short": ("Trắc nghiệm trả lời ngắn", "Ghi kết quả cho mỗi câu."),
    "written": ("Tự luận", "Trình bày bài làm theo yêu cầu của từng câu."),
}


def _require_non_empty_str(value, location):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{location} phải là chuỗi không rỗng.")


def validate_exam(exam, base):
    if not isinstance(exam, dict):
        raise ValueError("Dữ liệu đề thi phải là một đối tượng JSON.")
    profile = exam.get("profile", "practice")
    if profile not in ("practice", "thpt-math"):
        raise ValueError("Profile hợp lệ: practice, thpt-math.")
    _require_non_empty_str(exam.get("subject"), "Trường 'subject'")
    minutes = exam.get("minutes")
    if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes <= 0:
        raise ValueError("Trường 'minutes' phải là số nguyên dương.")
    masthead = exam.get("masthead")
    if masthead is not None and not isinstance(masthead, bool):
        raise ValueError("Trường 'masthead' phải là boolean.")
    show_bloom_tags = exam.get("show_bloom_tags")
    if show_bloom_tags is not None and not isinstance(show_bloom_tags, bool):
        raise ValueError("Trường 'show_bloom_tags' phải là boolean.")
    bloom_label_style = exam.get("bloom_label_style")
    if bloom_label_style is not None:
        validate_bloom_style(bloom_label_style)
    for opt_key in ("title", "code", "instructions"):
        val = exam.get(opt_key)
        if val is not None and not isinstance(val, str):
            raise ValueError(f"Trường '{opt_key}' phải là chuỗi.")
    parts = exam.get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= 4:
        raise ValueError("Đề cần 1–4 phần, mỗi phần có ít nhất một câu.")

    base_resolved = base.resolve()
    structure = []
    for heading, part in zip(("I", "II", "III", "IV"), parts):
        if not isinstance(part, dict):
            raise ValueError(f"Phần {heading} phải là một đối tượng JSON.")
        kind = part.get("type")
        if not isinstance(kind, str) or kind not in FORMATS:
            raise ValueError(
                f"Phần {heading}: loại câu hỏi không hợp lệ ({kind!r}). Hợp lệ: {', '.join(FORMATS)}."
            )
        part_instr = part.get("instruction")
        if part_instr is not None and not isinstance(part_instr, str):
            raise ValueError(f"Phần {heading}: trường 'instruction' phải là chuỗi.")
        questions = part.get("questions")
        if not isinstance(questions, list) or not questions:
            raise ValueError("Đề cần 1–4 phần, mỗi phần có ít nhất một câu.")
        structure.append((kind, len(questions)))

        for number, question in enumerate(questions, 1):
            if not isinstance(question, dict):
                raise ValueError(f"Phần {heading}, câu {number} phải là một đối tượng JSON.")
            _require_non_empty_str(question.get("text"), f"Phần {heading}, câu {number} ('text')")
            options = question.get("options")
            if options is None:
                options = []
            elif not isinstance(options, list):
                raise ValueError(f"Phần {heading}, câu {number}: 'options' phải là mảng.")
            if kind in ("choice", "true_false") and len(options) != 4:
                raise ValueError(f"Phần {heading}, câu {number} phải có bốn phương án hoặc bốn ý.")
            if kind in ("short", "written") and options:
                raise ValueError(f"Phần {heading}, câu {number} không có phương án lựa chọn.")
            for opt_idx, opt in enumerate(options, 1):
                _require_non_empty_str(opt, f"Phần {heading}, câu {number}, lựa chọn {opt_idx}")

            table = question.get("table")
            if table is not None:
                if not isinstance(table, list) or not table or not isinstance(table[0], list) or not table[0]:
                    raise ValueError(f"Bảng ở phần {heading}, câu {number} phải có số cột nhất quán.")
                col_count = len(table[0])
                for r_idx, row in enumerate(table, 1):
                    if not isinstance(row, list) or len(row) != col_count:
                        raise ValueError(f"Bảng ở phần {heading}, câu {number} phải có số cột nhất quán.")
                    for c_idx, cell in enumerate(row, 1):
                        if not isinstance(cell, str):
                            raise ValueError(
                                f"Phần {heading}, câu {number}, hàng {r_idx}, cột {c_idx}: ô bảng phải là chuỗi."
                            )

            after_table = question.get("after_table")
            if after_table is not None:
                if not isinstance(after_table, str):
                    raise ValueError(f"Phần {heading}, câu {number}: 'after_table' phải là chuỗi.")
                if table is None:
                    raise ValueError(
                        f"Phần {heading}, câu {number}: không thể dùng 'after_table' khi không có 'table'."
                    )

            image = question.get("image")
            if image is not None:
                _require_non_empty_str(image, f"Phần {heading}, câu {number} ('image')")
                img_path = (base / image).resolve()
                if not img_path.is_relative_to(base_resolved):
                    raise ValueError(f"Phần {heading}, câu {number}: đường dẫn ảnh không hợp lệ ({image}).")
                if not img_path.is_file():
                    raise ValueError(f"Phần {heading}, câu {number}: không tìm thấy tệp ảnh ({img_path}).")

            image_width_mm = question.get("image_width_mm")
            if image_width_mm is not None:
                if image is None:
                    raise ValueError(
                        f"Phần {heading}, câu {number}: không thể dùng 'image_width_mm' khi không có 'image'."
                    )
                if (
                    isinstance(image_width_mm, bool)
                    or not isinstance(image_width_mm, (int, float))
                    or not 10 <= image_width_mm <= 170
                ):
                    raise ValueError(
                        f"Phần {heading}, câu {number}: 'image_width_mm' phải trong khoảng 10–170."
                    )

            image_caption = question.get("image_caption")
            if image_caption is not None:
                if image is None:
                    raise ValueError(
                        f"Phần {heading}, câu {number}: không thể dùng 'image_caption' khi không có 'image'."
                    )
                if not isinstance(image_caption, str):
                    raise ValueError(f"Phần {heading}, câu {number}: 'image_caption' phải là chuỗi.")

            bloom = question.get("bloom")
            if bloom is not None:
                validate_bloom_level(bloom, f"Phần {heading}, câu {number}")

            sub_blooms = question.get("sub_blooms")
            if sub_blooms is not None:
                if kind != "true_false":
                    raise ValueError(
                        f"Phần {heading}, câu {number}: chỉ phần 'true_false' mới được dùng 'sub_blooms'."
                    )
                validate_sub_blooms(sub_blooms, f"Phần {heading}, câu {number}")

    if profile == "thpt-math":
        if structure != [("choice", 12), ("true_false", 4), ("short", 6)]:
            raise ValueError("Đề mô phỏng Toán THPT cần 12 câu lựa chọn, 4 câu đúng/sai và 6 câu trả lời ngắn.")
        if minutes != 90:
            raise ValueError("Đề mô phỏng Toán THPT có thời gian làm bài 90 phút.")


def choose_option_columns(kind, options):
    if kind != "choice" or len(options) != 4:
        return 1
    if any("\n" in opt or "\\begin{" in opt for opt in options):
        return 1
    max_len = max(approx_visual_length(opt) for opt in options)
    has_frac = any(cmd in opt for opt in options for cmd in (r"\frac", r"\dfrac", r"\tfrac", r"\cfrac"))
    if max_len <= 14 and not has_frac:
        return 4
    if max_len <= 34:
        return 2
    return 1


def resolve_image_width_mm(img_path, explicit_mm):
    if explicit_mm is not None:
        return float(explicit_mm)
    try:
        width_px = pymupdf.Pixmap(str(img_path)).width
        if width_px > 0:
            natural_mm = width_px * 25.4 / 96.0
            return max(25.0, min(90.0, natural_mm))
    except Exception:
        pass
    return 90.0


def _typst_string_literal(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def build_typst_source(exam, base, *, image_map=None, show_bloom=None, bloom_style=None):
    is_mock = exam.get("profile") == "thpt-math"
    has_masthead = is_mock or bool(exam.get("masthead"))
    code = exam.get("code")
    render_bloom = bool(exam.get("show_bloom_tags", False)) if show_bloom is None else bool(show_bloom)
    effective_bloom_style = bloom_style or exam.get("bloom_label_style") or "vn4"
    validate_bloom_style(effective_bloom_style)

    footer_suffix = f" – Mã đề {escape_typst_text(code)}" if code else ""
    lines = [
        '#set page(',
        '  paper: "a4",',
        '  margin: (left: 18mm, right: 18mm, top: 16mm, bottom: 16mm),',
        '  footer-descent: 8mm,',
        f'  footer: align(right)[#text(size: 11pt)[Trang #context counter(page).display("1/1", both: true){footer_suffix}]],',
        ')',
        '#set text(font: ("Times New Roman", "Liberation Serif", "DejaVu Serif"), size: 12pt, lang: "vi", fill: black)',
        '#set par(leading: 0.65em, spacing: 0.78em, justify: false)',
        '',
    ]

    blocks = ["\n".join(lines)]
    header_blocks = []
    if has_masthead:
        header_blocks.append(
            '#grid(columns: (1fr, 1fr), align: center, [*ĐỀ MÔ PHỎNG*], [*KỲ THI TỐT NGHIỆP THPT*])'
        )
    if not is_mock or exam.get("title"):
        title = exam.get("title") or "ĐỀ LUYỆN TẬP"
        header_blocks.append(f'#align(center)[*{escape_typst_text(title)}*]')
    header_blocks.append(f'#align(center)[*Môn: {escape_typst_text(exam["subject"])}*]')

    timing = f'Thời gian làm bài: {exam["minutes"]} phút'
    if has_masthead:
        timing += ', không kể thời gian phát đề'
    header_blocks.append(f'#align(center)[#emph[{escape_typst_text(timing)}]]')
    header_blocks.append(
        'Họ và tên: ..................................... #h(1.5em) Số báo danh: ................'
    )
    if code:
        header_blocks.append(
            f'#align(right)[#box(stroke: 0.6pt, inset: (x: 8pt, y: 4pt))[*Mã đề: {escape_typst_text(code)}*]]'
        )
    if exam.get("instructions"):
        header_blocks.append(render_inline_markup(exam["instructions"], allow_display=True))
    blocks.extend(header_blocks)

    for heading, part in zip(("I", "II", "III", "IV"), exam["parts"]):
        kind = part["type"]
        label, default_instr = FORMATS[kind]
        part_instr = render_inline_markup(part.get("instruction") or default_instr, allow_display=False)
        blocks.append(
            f'#v(0.45em)#block(sticky: true)[*PHẦN {heading}. {escape_typst_text(label)}* \\ #emph[{part_instr}]]'
        )

        for number, question in enumerate(part["questions"], 1):
            q_text = render_inline_markup(question["text"], allow_display=True)
            bloom_prefix = ""
            if render_bloom and question.get("bloom"):
                tag_text = escape_typst_text(format_bloom_tag(question["bloom"], effective_bloom_style))
                bloom_prefix = f'#text(size: 10pt, fill: luma(85))[{tag_text}] '
            blocks.append(f'*Câu {number}.* {bloom_prefix}{q_text}')

            if table := question.get("table"):
                ncols = len(table[0])
                col_spec = ", ".join(["1fr"] * ncols)
                header_cells = ", ".join(
                    f'[{render_inline_markup(cell, allow_display=False)}]'
                    for cell in table[0]
                )
                body_cells = []
                for row in table[1:]:
                    for cell in row:
                        body_cells.append(f'[{render_inline_markup(cell, allow_display=False)}]')
                body_str = (", " + ", ".join(body_cells)) if body_cells else ""
                blocks.append(
                    f'#table(columns: ({col_spec}), stroke: 0.5pt, inset: (x: 6pt, y: 4pt), '
                    f'table.header({header_cells}){body_str})'
                )
                if question.get("after_table"):
                    blocks.append(render_inline_markup(question["after_table"], allow_display=True))

            if image := question.get("image"):
                img_path = (base / image).resolve()
                width_mm = resolve_image_width_mm(img_path, question.get("image_width_mm"))
                rel_img = image_map[image] if (image_map and image in image_map) else image.replace("\\", "/")
                cap = question.get("image_caption")
                cap_markup = ""
                if cap and cap.strip():
                    cap_markup = f' \\ #v(2pt)#emph[{render_inline_markup(cap, allow_display=False)}]'
                blocks.append(
                    f'#block(breakable: false)[#align(center)[#image({_typst_string_literal(rel_img)}, '
                    f'width: {width_mm:.2f}mm){cap_markup}]]'
                )

            options = question.get("options", [])
            if options:
                keys = ("A.", "B.", "C.", "D.") if kind == "choice" else ("a)", "b)", "c)", "d)")
                cols = choose_option_columns(kind, options)
                col_spec = "1fr," if cols == 1 else ", ".join(["1fr"] * cols)
                sub_blooms = question.get("sub_blooms") if (render_bloom and kind == "true_false") else None
                cells = []
                for idx, (key, opt) in enumerate(zip(keys, options)):
                    sub_prefix = ""
                    if sub_blooms and idx < len(sub_blooms):
                        sub_tag = escape_typst_text(format_bloom_tag(sub_blooms[idx], effective_bloom_style))
                        sub_prefix = f'#text(size: 9.5pt, fill: luma(85))[{sub_tag}] '
                    cells.append(f'[*{key}* {sub_prefix}{render_inline_markup(opt, allow_display=False)}]')
                blocks.append(
                    f'#pad(left: 6mm)[#grid(columns: ({col_spec}), row-gutter: 0.85em, column-gutter: 0.8em, '
                    f'{", ".join(cells)})]'
                )

    blocks.append('#v(0.8em)#align(center)[*—— HẾT ——*]')
    return "\n\n".join(blocks) + "\n"


def inspect_pdf(pdf, exam=None, preview=None):
    page_texts = []
    with pymupdf.open(pdf) as document:
        if not document.page_count:
            raise ValueError("PDF không có trang.")
        for page in document:
            if abs(page.rect.width - 595.28) > 2 or abs(page.rect.height - 841.89) > 2:
                raise ValueError(f"Trang {page.number + 1} không đúng khổ A4 dọc.")
            text = page.get_text()
            if not text.strip():
                raise ValueError(f"Trang {page.number + 1} không có lớp văn bản.")
            page_texts.append(text)
            if preview:
                preview.mkdir(parents=True, exist_ok=True)
                page.get_pixmap(dpi=144, alpha=False).save(preview / f"page-{page.number + 1:02}.png")

    if exam is None:
        return

    full_text = "\n".join(page_texts)
    norm_text = re.sub(r"\s+", " ", full_text)
    if "HẾT" not in full_text:
        raise ValueError("PDF thiếu dòng kết thúc '—— HẾT ——'.")
    code = exam.get("code")
    if code and code not in full_text:
        raise ValueError(f"PDF thiếu mã đề '{code}'.")

    total_questions = 0
    for heading, part in zip(("I", "II", "III", "IV"), exam["parts"]):
        if f"PHẦN {heading}." not in full_text:
            raise ValueError(f"PDF thiếu tiêu đề 'PHẦN {heading}.'.")
        total_questions += len(part["questions"])
        for number, question in enumerate(part["questions"], 1):
            for row in question.get("table") or []:
                for cell in row:
                    for kind, val in split_math_segments(cell):
                        tokens = val.split() if kind == "text" else re.findall(r"\d+", val)
                        for tok in tokens:
                            if tok not in norm_text:
                                raise ValueError(
                                    f"Nội dung bảng bị thiếu khi xuất PDF (phần {heading}, câu {number}): '{tok}'."
                                )

    found_questions = len(re.findall(r"Câu\s+\d+\.", full_text))
    if found_questions < total_questions:
        raise ValueError(f"PDF thiếu câu hỏi (tìm thấy {found_questions}/{total_questions}).")


def compile_exam_pdf(
    exam,
    base,
    output,
    *,
    preview=None,
    emit_typ=None,
    show_bloom=None,
    bloom_style=None,
):
    validate_exam(exam, base)
    with TemporaryDirectory(prefix="practice-exam-") as directory:
        staging = Path(directory)
        image_map = {}
        img_counter = 0
        for part in exam["parts"]:
            for question in part["questions"]:
                if img := question.get("image"):
                    if img not in image_map:
                        src = (base / img).resolve()
                        staged_name = f"img_{img_counter}{src.suffix.lower()}"
                        img_counter += 1
                        shutil.copy2(src, staging / staged_name)
                        image_map[img] = staged_name

        typ_source = build_typst_source(
            exam,
            base,
            image_map=image_map,
            show_bloom=show_bloom,
            bloom_style=bloom_style,
        )
        typ_path = staging / "exam.typ"
        typ_path.write_text(typ_source, encoding="utf-8")
        if emit_typ is not None:
            emit_typ.parent.mkdir(parents=True, exist_ok=True)
            emit_typ.write_text(typ_source, encoding="utf-8")

        pdf_bytes = typst.compile(str(typ_path), root=str(staging))
        staged_pdf = staging / "exam.pdf"
        staged_pdf.write_bytes(pdf_bytes)
        inspect_pdf(staged_pdf, exam=exam, preview=preview)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(pdf_bytes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", type=Path, help="Directory for per-page PNGs")
    parser.add_argument("--emit-typ", type=Path, help="Optional path to save intermediate Typst source")
    bloom_group = parser.add_mutually_exclusive_group()
    bloom_group.add_argument(
        "--show-bloom",
        action="store_true",
        help="Hiển thị nhãn mức độ Bloom trên PDF đề luyện (ghi đè show_bloom_tags trong JSON)",
    )
    bloom_group.add_argument(
        "--hide-bloom",
        action="store_true",
        help="Ép ẩn nhãn mức độ Bloom trên PDF phát thí sinh (ghi đè show_bloom_tags trong JSON)",
    )
    parser.add_argument(
        "--bloom-style",
        choices=BLOOM_LABEL_STYLES,
        help="Kiểu hiển thị nhãn Bloom khi bật: vn4, bloom6 hoặc both",
    )
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".pdf":
            parser.error("Output must end in .pdf.")
        exam = json.loads(args.input.read_text(encoding="utf-8-sig"))
        show_bloom = True if args.show_bloom else (False if args.hide_bloom else None)
        compile_exam_pdf(
            exam,
            args.input.parent,
            args.output,
            preview=args.preview,
            emit_typ=args.emit_typ,
            show_bloom=show_bloom,
            bloom_style=args.bloom_style,
        )
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError, RuntimeError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
