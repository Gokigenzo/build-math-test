"""Create a printable practice exam from UTF-8 JSON."""
import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

from math_omml import latex_to_omml, split_math_segments


FORMATS = {
    "choice": ("Trắc nghiệm nhiều lựa chọn", "Chọn một phương án cho mỗi câu."),
    "true_false": ("Trắc nghiệm đúng/sai", "Xác định đúng hoặc sai cho từng ý."),
    "short": ("Trắc nghiệm trả lời ngắn", "Ghi kết quả cho mỗi câu."),
    "written": ("Tự luận", "Trình bày bài làm theo yêu cầu của từng câu."),
}


def add_text(paragraph, text):
    for kind, content in split_math_segments(text):
        if kind == "text":
            paragraph.add_run(content)
        else:
            paragraph._p.append(latex_to_omml(content, strict=True))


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


def add_questions(document, exam, base):
    for heading, part in zip(("I", "II", "III", "IV"), exam["parts"]):
        kind = part["type"]
        label, instruction = FORMATS[kind]
        questions = part["questions"]
        document.add_heading(f"PHẦN {heading}. {label}", level=1)
        document.add_paragraph(part.get("instruction", instruction)).paragraph_format.keep_with_next = True
        for number, question in enumerate(questions, 1):
            paragraph = document.add_paragraph()
            paragraph.add_run(f"Câu {number}. ").bold = True
            add_text(paragraph, question["text"])
            if question.get("table"):
                rows = question["table"]
                if not rows[0] or any(len(row) != len(rows[0]) for row in rows):
                    raise ValueError(f"Bảng ở phần {heading}, câu {number} phải có số cột nhất quán.")
                paragraph.paragraph_format.keep_with_next = True
                table = document.add_table(rows=len(rows), cols=len(rows[0]))
                table.style = "Table Grid"
                for index, (row, values) in enumerate(zip(table.rows, rows)):
                    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
                    if index == 0:
                        row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
                    for cell, value in zip(row.cells, values):
                        add_text(cell.paragraphs[0], value)
                if question.get("after_table"):
                    paragraph = document.add_paragraph()
                    add_text(paragraph, question["after_table"])
            options = question.get("options", [])
            if kind in ("choice", "true_false") and len(options) != 4:
                raise ValueError(f"Phần {heading}, câu {number} phải có bốn phương án hoặc bốn ý.")
            if kind in ("short", "written") and options:
                raise ValueError(f"Phần {heading}, câu {number} không có phương án lựa chọn.")
            if image := question.get("image"):
                paragraph.paragraph_format.keep_with_next = True
                figure = document.add_paragraph()
                figure.alignment = WD_ALIGN_PARAGRAPH.CENTER
                figure.add_run().add_picture(str(base / image), width=Mm(90))
                paragraph = figure
            if options:
                paragraph.paragraph_format.keep_with_next = True
            keys = ("A.", "B.", "C.", "D.") if kind == "choice" else ("a)", "b)", "c)", "d)")
            for index, (key, option) in enumerate(zip(keys, options)):
                paragraph = document.add_paragraph()
                paragraph.paragraph_format.left_indent = Mm(6)
                paragraph.paragraph_format.keep_with_next = index < len(options) - 1
                paragraph.add_run(key + " ").bold = True
                add_text(paragraph, option)


def create_exam(exam, base, output):
    parts = exam["parts"]
    if not 1 <= len(parts) <= 4 or any(not part["questions"] for part in parts):
        raise ValueError("Đề cần 1–4 phần, mỗi phần có ít nhất một câu.")
    is_mock = exam.get("profile") == "thpt-math"
    if is_mock:
        structure = [(part["type"], len(part["questions"])) for part in parts]
        if structure != [("choice", 12), ("true_false", 4), ("short", 6)]:
            raise ValueError("Đề mô phỏng Toán THPT cần 12 câu lựa chọn, 4 câu đúng/sai và 6 câu trả lời ngắn.")
        if exam["minutes"] != 90:
            raise ValueError("Đề mô phỏng Toán THPT có thời gian làm bài 90 phút.")
    elif exam.get("profile", "practice") != "practice":
        raise ValueError("Profile hợp lệ: practice, thpt-math.")

    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin = section.right_margin = Mm(18)
    section.top_margin = section.bottom_margin = Mm(16)
    section.footer_distance = Mm(8)
    for name in ("Normal", "Heading 1"):
        style = document.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(12)
        style.font.color.rgb = RGBColor(0, 0, 0)
        fonts = style.element.get_or_add_rPr().rFonts
        fonts.set(qn("w:eastAsia"), "Times New Roman")
        fonts.set(qn("w:cs"), "Times New Roman")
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
    if not is_mock or "title" in exam:
        add_centered(document, exam.get("title", "ĐỀ LUYỆN TẬP"), bold=True)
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
        label = document.add_paragraph(f"Mã đề: {code}")
        label.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        label.runs[0].bold = True
        label.paragraph_format.keep_with_next = True
    if exam.get("instructions"):
        add_text(document.add_paragraph(), exam["instructions"])

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run("Trang ")
    field(footer, "PAGE")
    footer.add_run("/")
    field(footer, "NUMPAGES")
    if code:
        footer.add_run(f" – Mã đề {code}")

    add_questions(document, exam, base)
    end = document.add_paragraph()
    end.alignment = WD_ALIGN_PARAGRAPH.CENTER
    end.add_run("—— HẾT ——").bold = True
    document.paragraphs[-2].paragraph_format.keep_with_next = True
    document.save(output)


def inspect_pdf(pdf, preview=None):
    with pymupdf.open(pdf) as document:
        if not document.page_count:
            raise ValueError("PDF không có trang.")
        for page in document:
            if abs(page.rect.width - 595.28) > 2 or abs(page.rect.height - 841.89) > 2:
                raise ValueError(f"Trang {page.number + 1} không đúng khổ A4 dọc.")
            if not page.get_text().strip():
                raise ValueError(f"Trang {page.number + 1} không có lớp văn bản.")
            if preview:
                preview.mkdir(parents=True, exist_ok=True)
                page.get_pixmap(dpi=144, alpha=False).save(preview / f"page-{page.number + 1:02}.png")


def export_pdf(source, renderer):
    """Run a local PDF engine from the skill's export command."""
    pdf = source.with_suffix(".pdf")
    genoffice = shutil.which("genoffice")
    if renderer == "genoffice" or (renderer is None and genoffice):
        if not genoffice:
            raise ValueError("Không tìm thấy GenOffice trong PATH.")
        command = [genoffice, "convert", str(source), "--to", "pdf", "--out", str(pdf)]
    else:
        soffice = renderer or shutil.which("soffice") or shutil.which("libreoffice")
        if not soffice and os.name == "nt":
            for key in ("ProgramFiles", "ProgramFiles(x86)"):
                program_files = os.environ.get(key)
                if program_files:
                    candidate = Path(program_files) / "LibreOffice/program/soffice.com"
                    if candidate.is_file():
                        soffice = str(candidate)
                        break
        if not soffice:
            raise ValueError("Cần GenOffice hoặc LibreOffice để xuất PDF.")
        profile = source.parent / "office-profile"
        command = [
            soffice, f"-env:UserInstallation={profile.as_uri()}", "--headless",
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
            with TemporaryDirectory(prefix="practice-exam-") as directory:
                staging = Path(directory)
                docx = staging / args.output.with_suffix(".docx").name
                create_exam(exam, args.input.parent, docx)
                pdf = export_pdf(docx, args.renderer)
                inspect_pdf(pdf, args.preview)
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_bytes(pdf.read_bytes())
        else:
            parser.error("Output must end in .pdf or .docx.")
    except (ValueError, KeyError, OSError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
