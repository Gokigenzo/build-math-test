"""Create a printable practice exam from UTF-8 JSON."""
import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

from math_omml import (
    approx_visual_length,
    latex_to_omml,
    latex_to_omml_para,
    latex_to_styled_runs,
    split_math_segments,
)


FORMATS = {
    "choice": ("Trắc nghiệm nhiều lựa chọn", "Chọn một phương án cho mỗi câu."),
    "true_false": ("Trắc nghiệm đúng/sai", "Xác định đúng hoặc sai cho từng ý."),
    "short": ("Trắc nghiệm trả lời ngắn", "Ghi kết quả cho mỗi câu."),
    "written": ("Tự luận", "Trình bày bài làm theo yêu cầu của từng câu."),
}


def add_text(paragraph, text, *, document=None, allow_display=True):
    segments = split_math_segments(text)
    has_content = bool(paragraph.text) or len(paragraph._p) > 0
    for idx, (kind, content) in enumerate(segments):
        if kind == "text":
            chunk = content
            if allow_display and document is not None:
                if idx + 1 < len(segments) and segments[idx + 1][0] == "display":
                    chunk = chunk.rstrip()
                if idx > 0 and segments[idx - 1][0] == "display":
                    chunk = chunk.lstrip()
            if chunk:
                paragraph.add_run(chunk)
                has_content = True
        elif kind == "display" and allow_display and document is not None:
            if has_content:
                paragraph.paragraph_format.keep_with_next = True
            math_para = document.add_paragraph()
            math_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            math_para.paragraph_format.space_before = Pt(3)
            math_para.paragraph_format.space_after = Pt(3)
            math_para._p.append(latex_to_omml_para(content, align="center", strict=True))
            has_trailing = any(
                k != "text" or v.strip()
                for k, v in segments[idx + 1:]
            )
            if has_trailing:
                math_para.paragraph_format.keep_with_next = True
                paragraph = document.add_paragraph()
                has_content = False
            else:
                paragraph = math_para
                has_content = True
        else:
            paragraph._p.append(latex_to_omml(content, strict=True))
            has_content = True
    return paragraph


def add_table_cell_text(paragraph, text, *, mode="omml"):
    if mode == "omml":
        add_text(paragraph, text, allow_display=False)
        return
    for kind, content in split_math_segments(text):
        if kind == "text":
            if content:
                paragraph.add_run(content)
        else:
            for run_text, italic, script in latex_to_styled_runs(content):
                run = paragraph.add_run(run_text)
                run.italic = italic
                if script == "sub":
                    run.font.subscript = True
                elif script == "sup":
                    run.font.superscript = True


def configure_style_font(style, font_name="Times New Roman", size_pt=12):
    style.font.name = font_name
    style.font.size = Pt(size_pt)
    style.font.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rfonts.attrib.pop(qn(attr), None)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font_name)
    color_el = rpr.find(qn("w:color"))
    if color_el is not None:
        for attr in ("w:themeColor", "w:themeShade", "w:themeTint"):
            color_el.attrib.pop(qn(attr), None)
    half_pt = str(int(round(size_pt * 2)))
    sz_cs = rpr.find(qn("w:szCs"))
    if sz_cs is None:
        sz_cs = OxmlElement("w:szCs")
        rpr.append(sz_cs)
    sz_cs.set(qn("w:val"), half_pt)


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
            raise ValueError(f"Phần {heading}: loại câu hỏi không hợp lệ ({kind!r}). Hợp lệ: {', '.join(FORMATS)}.")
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
                    raise ValueError(f"Phần {heading}, câu {number}: không thể dùng 'after_table' khi không có 'table'.")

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

    if profile == "thpt-math":
        if structure != [("choice", 12), ("true_false", 4), ("short", 6)]:
            raise ValueError("Đề mô phỏng Toán THPT cần 12 câu lựa chọn, 4 câu đúng/sai và 6 câu trả lời ngắn.")
        if minutes != 90:
            raise ValueError("Đề mô phỏng Toán THPT có thời gian làm bài 90 phút.")


def field(paragraph, name):
    element = OxmlElement("w:fldSimple")
    element.set(qn("w:instr"), name)
    paragraph._p.append(element)


def add_centered(document, text, *, bold=False):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run(text).bold = bold
    paragraph.paragraph_format.keep_with_next = True
    return paragraph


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


def add_code_box(document, code):
    box = document.add_table(rows=1, cols=1)
    box.alignment = WD_TABLE_ALIGNMENT.RIGHT
    box.autofit = False
    cell = box.cell(0, 0)
    cell.width = Mm(min(60.0, max(32.0, 20.0 + len(code) * 2.5)))
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    box._tbl.tblPr.append(borders)
    p_code = cell.paragraphs[0]
    p_code.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_code.paragraph_format.space_before = Pt(2)
    p_code.paragraph_format.space_after = Pt(2)
    p_code.paragraph_format.keep_with_next = True
    p_code.add_run(f"Mã đề: {code}").bold = True
    return box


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


def add_questions(document, exam, base, *, table_math_mode="omml"):
    for heading, part in zip(("I", "II", "III", "IV"), exam["parts"]):
        kind = part["type"]
        label, instruction = FORMATS[kind]
        questions = part["questions"]
        document.add_heading(f"PHẦN {heading}. {label}", level=1)
        instr_para = document.add_paragraph()
        instr_para.paragraph_format.keep_with_next = True
        add_text(instr_para, part.get("instruction") or instruction, document=document, allow_display=False)
        for number, question in enumerate(questions, 1):
            paragraph = document.add_paragraph()
            paragraph.add_run(f"Câu {number}. ").bold = True
            paragraph = add_text(paragraph, question["text"], document=document)
            has_trailing_table = False
            if question.get("table"):
                rows = question["table"]
                paragraph.paragraph_format.keep_with_next = True
                table = document.add_table(rows=len(rows), cols=len(rows[0]))
                table.style = "Table Grid"
                for index, (row, values) in enumerate(zip(table.rows, rows)):
                    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
                    if index == 0:
                        row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
                    for cell, value in zip(row.cells, values):
                        add_table_cell_text(cell.paragraphs[0], value, mode=table_math_mode)
                if question.get("after_table"):
                    paragraph = document.add_paragraph()
                    paragraph.paragraph_format.space_before = Pt(4)
                    paragraph = add_text(paragraph, question["after_table"], document=document)
                else:
                    has_trailing_table = True
            options = question.get("options", [])
            if image := question.get("image"):
                if has_trailing_table:
                    for cell in table.rows[-1].cells:
                        for cell_p in cell.paragraphs:
                            cell_p.paragraph_format.keep_with_next = True
                    has_trailing_table = False
                else:
                    paragraph.paragraph_format.keep_with_next = True
                img_path = (base / image).resolve()
                figure = document.add_paragraph()
                figure.alignment = WD_ALIGN_PARAGRAPH.CENTER
                width_mm = resolve_image_width_mm(img_path, question.get("image_width_mm"))
                figure.add_run().add_picture(str(img_path), width=Mm(width_mm))
                paragraph = figure
                if (caption := question.get("image_caption")) and caption.strip():
                    figure.paragraph_format.keep_with_next = True
                    cap_para = document.add_paragraph()
                    cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    cap_para.paragraph_format.space_before = Pt(2)
                    add_text(cap_para, caption, document=document, allow_display=False)
                    for run in cap_para.runs:
                        run.italic = True
                    paragraph = cap_para
            if options:
                if has_trailing_table:
                    for cell in table.rows[-1].cells:
                        for cell_p in cell.paragraphs:
                            cell_p.paragraph_format.keep_with_next = True
                else:
                    paragraph.paragraph_format.keep_with_next = True
            keys = ("A.", "B.", "C.", "D.") if kind == "choice" else ("a)", "b)", "c)", "d)")
            cols = choose_option_columns(kind, options)
            tab_positions = (Mm(48), Mm(90), Mm(132)) if cols == 4 else ((Mm(90),) if cols == 2 else ())
            items = list(zip(keys, options))
            opt_rows = [items[i:i + cols] for i in range(0, len(items), cols)]
            for row_idx, opt_row in enumerate(opt_rows):
                paragraph = document.add_paragraph()
                paragraph.paragraph_format.left_indent = Mm(6)
                for pos in tab_positions:
                    paragraph.paragraph_format.tab_stops.add_tab_stop(pos, WD_TAB_ALIGNMENT.LEFT)
                paragraph.paragraph_format.keep_with_next = row_idx < len(opt_rows) - 1
                for col_idx, (key, option) in enumerate(opt_row):
                    if col_idx > 0:
                        paragraph.add_run("\t")
                    paragraph.add_run(key + " ").bold = True
                    add_text(paragraph, option, document=document, allow_display=False)


def create_exam(exam, base, output, *, table_math_mode="omml"):
    validate_exam(exam, base)
    is_mock = exam.get("profile") == "thpt-math"

    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin = section.right_margin = Mm(18)
    section.top_margin = section.bottom_margin = Mm(16)
    section.footer_distance = Mm(8)
    for name in ("Normal", "Heading 1", "Heading 1 Char"):
        if name in document.styles:
            configure_style_font(document.styles[name], font_name="Times New Roman", size_pt=12)
    normal = document.styles["Normal"].paragraph_format
    normal.space_after = Pt(4)
    normal.line_spacing = 1.12

    if is_mock:
        masthead = document.add_table(rows=1, cols=2)
        for cell, text in zip(masthead.rows[0].cells, (
            "ĐỀ MÔ PHỎNG", "KỲ THI TỐT NGHIỆP THPT",
        )):
            paragraph = cell.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.keep_with_next = True
            paragraph.add_run(text).bold = True
    if not is_mock or exam.get("title"):
        add_centered(document, exam.get("title") or "ĐỀ LUYỆN TẬP", bold=True)
    add_centered(document, f'Môn: {exam["subject"]}', bold=True)
    timing = f'Thời gian làm bài: {exam["minutes"]} phút'
    if is_mock:
        timing += ", không kể thời gian phát đề"
    add_centered(document, timing).runs[0].italic = True

    identity = document.add_paragraph()
    identity.add_run("Họ và tên: .....................................    Số báo danh: ................")
    identity.paragraph_format.keep_with_next = True
    code = exam.get("code")
    if code:
        add_code_box(document, code)
    if exam.get("instructions"):
        instr = document.add_paragraph()
        if code:
            instr.paragraph_format.space_before = Pt(4)
        add_text(instr, exam["instructions"], document=document)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run("Trang ")
    field(footer, "PAGE")
    footer.add_run("/")
    field(footer, "NUMPAGES")
    if code:
        footer.add_run(f" – Mã đề {code}")

    add_questions(document, exam, base, table_math_mode=table_math_mode)
    end = document.add_paragraph()
    end.alignment = WD_ALIGN_PARAGRAPH.CENTER
    end.paragraph_format.space_before = Pt(8)
    end.add_run("—— HẾT ——").bold = True
    body_blocks = [el for el in document.element.body if el.tag.endswith(("}p", "}tbl"))]
    if len(body_blocks) >= 2 and body_blocks[-2].tag.endswith("}tbl") and document.tables:
        for cell in document.tables[-1].rows[-1].cells:
            for cell_p in cell.paragraphs:
                cell_p.paragraph_format.keep_with_next = True
    elif len(document.paragraphs) >= 2:
        document.paragraphs[-2].paragraph_format.keep_with_next = True
    document.save(output)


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


def _is_executable_file(path):
    return path.is_file() and (os.name == "nt" or os.access(path, os.X_OK))


def find_genoffice():
    if found := shutil.which("genoffice"):
        return found
    if os.name == "nt":
        candidates = []
        for env_key, rel in (
            ("LOCALAPPDATA", "Programs/GenOffice/resources/cli/genoffice.cmd"),
            ("ProgramFiles", "GenOffice/resources/cli/genoffice.cmd"),
        ):
            if base_dir := os.environ.get(env_key):
                candidates.append(Path(base_dir) / rel)
    else:
        candidates = [
            Path("/opt/GenOffice/resources/cli/genoffice"),
            Path("/usr/local/bin/genoffice"),
            Path.home() / ".local/bin/genoffice",
        ]
    for candidate in candidates:
        if _is_executable_file(candidate):
            return str(candidate)
    return None


def find_libreoffice():
    if found := (shutil.which("soffice") or shutil.which("libreoffice")):
        return found
    if os.name == "nt":
        for key in ("ProgramFiles", "ProgramFiles(x86)"):
            if program_files := os.environ.get(key):
                candidate = Path(program_files) / "LibreOffice/program/soffice.com"
                if candidate.is_file():
                    return str(candidate)
    return None


def resolve_renderer(renderer):
    if renderer is None:
        if genoffice := find_genoffice():
            return "genoffice", genoffice
        if soffice := find_libreoffice():
            return "libreoffice", soffice
        raise ValueError("Cần GenOffice hoặc LibreOffice để xuất PDF.")
    if renderer == "genoffice":
        genoffice = find_genoffice()
        if not genoffice:
            raise ValueError("Không tìm thấy GenOffice trong PATH hoặc thư mục cài đặt mặc định.")
        return "genoffice", genoffice
    if renderer in ("soffice", "libreoffice"):
        soffice = find_libreoffice()
        if not soffice:
            raise ValueError("Không tìm thấy LibreOffice (soffice).")
        return "libreoffice", soffice
    candidate = Path(renderer)
    resolved = str(candidate) if candidate.is_file() else shutil.which(renderer)
    if not resolved:
        raise ValueError(f"Không tìm thấy trình kết xuất PDF: {renderer}")
    engine = "genoffice" if Path(resolved).stem.lower() == "genoffice" else "libreoffice"
    return engine, resolved


def export_pdf(source, engine, binary):
    """Run a local PDF engine from the skill's export command."""
    pdf = source.with_suffix(".pdf")
    if engine == "genoffice":
        command = [binary, "convert", str(source), "--to", "pdf", "--out", str(pdf)]
    else:
        profile = source.parent / "office-profile"
        command = [
            binary, f"-env:UserInstallation={profile.as_uri()}", "--headless",
            "--convert-to", "pdf", "--outdir", str(source.parent), str(source),
        ]
    result = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=150)
    if result.returncode or not pdf.is_file():
        detail = (result.stderr or result.stdout).strip()
        raise ValueError(f"Kết xuất PDF thất bại ({result.returncode}). {detail}")
    return pdf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--renderer", help="genoffice or path to LibreOffice's soffice")
    parser.add_argument("--preview", type=Path, help="Directory for per-page PNGs")
    args = parser.parse_args()
    try:
        exam = json.loads(args.input.read_text(encoding="utf-8-sig"))
        if args.output.suffix.lower() == ".docx":
            if args.preview or args.renderer:
                parser.error("--preview and --renderer require PDF output.")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            create_exam(exam, args.input.parent, args.output)
        elif args.output.suffix.lower() == ".pdf":
            engine, binary = resolve_renderer(args.renderer)
            table_math_mode = "runs" if engine == "genoffice" else "omml"
            with TemporaryDirectory(prefix="practice-exam-") as directory:
                staging = Path(directory)
                docx = staging / args.output.with_suffix(".docx").name
                create_exam(exam, args.input.parent, docx, table_math_mode=table_math_mode)
                pdf = export_pdf(docx, engine, binary)
                inspect_pdf(pdf, exam=exam, preview=args.preview)
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_bytes(pdf.read_bytes())
        else:
            parser.error("Output must end in .pdf or .docx.")
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
