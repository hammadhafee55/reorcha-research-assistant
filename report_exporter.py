import io
import re
from datetime import datetime
from docx import Document
from docx.shared import Pt
from fpdf import FPDF


def _strip_markdown_inline(text: str) -> str:
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = re.sub(r"`(.*?)`", r"\1", text)
    return text.strip()


def _to_latin1_safe(text: str) -> str:
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u2026": "...",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def build_docx_bytes(topic: str, report_markdown: str) -> bytes:
    doc = Document()
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(11)

    doc.add_heading(f"Research Intelligence Report: {topic or 'Untitled Topic'}", level=0)
    doc.add_paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")

    for raw_line in (report_markdown or "").splitlines():
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith("### "):
            doc.add_heading(_strip_markdown_inline(line[4:]), level=3)
        elif line.startswith("## "):
            doc.add_heading(_strip_markdown_inline(line[3:]), level=2)
        elif line.startswith("# "):
            doc.add_heading(_strip_markdown_inline(line[2:]), level=1)
        elif line.startswith(("- ", "* ")):
            doc.add_paragraph(_strip_markdown_inline(line[2:]), style="List Bullet")
        else:
            doc.add_paragraph(_strip_markdown_inline(line))

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()


def build_pdf_bytes(topic: str, report_markdown: str) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)

    effective_width = pdf.w - pdf.l_margin - pdf.r_margin

    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(
        effective_width,
        9,
        _to_latin1_safe(f"Research Intelligence Report: {topic or 'Untitled Topic'}"),
    )
    pdf.ln(2)

    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(
        effective_width,
        6,
        _to_latin1_safe(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}"),
    )
    pdf.ln(4)

    for raw_line in (report_markdown or "").splitlines():
        line = raw_line.strip()
        if not line:
            pdf.ln(2)
            continue

        clean = _to_latin1_safe(_strip_markdown_inline(line))
        pdf.set_x(pdf.l_margin)

        if line.startswith("### "):
            pdf.set_font("Helvetica", "B", 12)
            pdf.multi_cell(effective_width, 7, _to_latin1_safe(_strip_markdown_inline(line[4:])))
            pdf.ln(1)
        elif line.startswith("## "):
            pdf.set_font("Helvetica", "B", 13)
            pdf.multi_cell(effective_width, 8, _to_latin1_safe(_strip_markdown_inline(line[3:])))
            pdf.ln(1)
        elif line.startswith("# "):
            pdf.set_font("Helvetica", "B", 15)
            pdf.multi_cell(effective_width, 9, _to_latin1_safe(_strip_markdown_inline(line[2:])))
            pdf.ln(2)
        elif line.startswith(("- ", "* ")):
            pdf.set_font("Helvetica", "", 10.5)
            pdf.multi_cell(
                effective_width,
                6,
                _to_latin1_safe(f"- {_strip_markdown_inline(line[2:])}"),
            )
        else:
            pdf.set_font("Helvetica", "", 10.5)
            pdf.multi_cell(effective_width, 6, clean)

    out = pdf.output()
    return bytes(out) if isinstance(out, (bytearray, bytes)) else str(out).encode("latin-1")