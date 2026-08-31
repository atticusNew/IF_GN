"""
Builds a publisher-ready PDF of the manuscript from
"INSUFFICIENT FAIR - MANUSCRIPT.txt".

Usage:
    pip install fpdf2
    python3 build_pdf.py

Requires the Liberation Serif TrueType fonts to be available on the
system (package "fonts-liberation" on Debian/Ubuntu), or edit FONT_DIR
below to point at another Times-compatible Unicode font family with
Regular/Bold/Italic/BoldItalic weights.
"""
import re
from fpdf import FPDF

SRC = "INSUFFICIENT FAIR - MANUSCRIPT.txt"
OUT = "INSUFFICIENT FAIR - MANUSCRIPT.pdf"
FONT_DIR = "/usr/share/fonts/truetype/liberation/"
FONT = "LiberationSerif"

TITLE = "INSUFFICIENT FAIR"
SUBTITLE = "A Graphic Novel"
BYLINE = "by Michael William"

CHAPTER_RE = re.compile(r"^(PROLOGUE|CHAPTER\s+\d+.*)$")
PAGE_RE = re.compile(r"^PAGES?\s+.*$")
PANEL_RE = re.compile(r"^(PANEL\s+\d+|SPREAD|LEFT PAGE|RIGHT PAGE|INSET PANEL)$")
LABEL_RE = re.compile(
    r"^(CAPTION|TITLE|INSERT TEXT|LETTER|SFX)(\s*\([^)]*\))?:\s*(.*)$", re.DOTALL
)
NAME_LINE_RE = re.compile(
    r"^([A-Z][A-Z0-9 .'\u2019]*?)(\s*\([^)]*\))?:\s*(.*)$", re.DOTALL
)


def is_character_name(name):
    name = name.strip()
    if not name or not name.isupper():
        return False
    if len(name) > 32:
        return False
    if len(name.split()) > 4:
        return False
    return True


class Manuscript(FPDF):
    def footer(self):
        self.set_y(-54)
        self.set_font(FONT, "", 10)
        self.set_text_color(90, 90, 90)
        self.cell(0, 12, f"{self.page_no()}", align="C")
        self.set_text_color(0, 0, 0)


def build():
    text = open(SRC, encoding="utf-8").read()
    blocks = [b.strip() for b in text.split("\n\n")]
    blocks = [b for b in blocks if b]

    pdf = Manuscript(orientation="P", unit="pt", format="Letter")
    pdf.add_font(FONT, "", FONT_DIR + "LiberationSerif-Regular.ttf")
    pdf.add_font(FONT, "B", FONT_DIR + "LiberationSerif-Bold.ttf")
    pdf.add_font(FONT, "I", FONT_DIR + "LiberationSerif-Italic.ttf")
    pdf.add_font(FONT, "BI", FONT_DIR + "LiberationSerif-BoldItalic.ttf")
    pdf.set_margins(72, 72, 72)
    pdf.set_auto_page_break(auto=True, margin=72)

    # Title page
    pdf.add_page()
    pdf.set_y(280)
    pdf.set_font(FONT, "B", 26)
    pdf.cell(0, 34, TITLE, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_font(FONT, "I", 15)
    pdf.cell(0, 22, SUBTITLE, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(30)
    pdf.set_font(FONT, "", 13)
    pdf.cell(0, 18, BYLINE, align="C", new_x="LMARGIN", new_y="NEXT")

    def add_chapter(title):
        pdf.add_page()
        pdf.set_font(FONT, "B", 16)
        pdf.multi_cell(0, 20, title, align="C")
        pdf.ln(14)

    def add_page_label(label):
        if pdf.get_y() > 90:
            pdf.ln(6)
            pdf.set_draw_color(180, 180, 180)
            y = pdf.get_y()
            pdf.line(72, y, 612 - 72, y)
            pdf.ln(6)
        pdf.set_font(FONT, "B", 12)
        pdf.cell(0, 16, label, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

    def add_panel_label(label):
        pdf.set_font(FONT, "BI", 11.5)
        pdf.set_x(72 + 14)
        pdf.cell(0, 15, label, new_x="LMARGIN", new_y="NEXT")
        pdf.set_x(72)

    def add_description(t):
        pdf.set_font(FONT, "I", 11.5)
        pdf.set_text_color(50, 50, 50)
        pdf.multi_cell(0, 15, t)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(2)

    def add_prefixed(prefix, content):
        pdf.set_x(72)
        lines = content.split("\n")
        pdf.set_font(FONT, "B", 11.5)
        pdf.write(15, prefix + ": ")
        pdf.set_font(FONT, "", 11.5)
        pdf.write(15, lines[0])
        pdf.ln(18)
        for extra in lines[1:]:
            pdf.set_x(72)
            pdf.write(15, extra)
            pdf.ln(18)
        pdf.ln(2)

    for b in blocks:
        if CHAPTER_RE.match(b):
            add_chapter(b)
        elif PAGE_RE.match(b):
            add_page_label(b)
        elif PANEL_RE.match(b):
            add_panel_label(b)
        elif LABEL_RE.match(b):
            m = LABEL_RE.match(b)
            label, attr, content = m.group(1), (m.group(2) or "").strip(), m.group(3)
            add_prefixed(label + (f" {attr}" if attr else ""), content)
        elif NAME_LINE_RE.match(b) and is_character_name(NAME_LINE_RE.match(b).group(1)):
            m = NAME_LINE_RE.match(b)
            name, attr, content = m.group(1).strip(), (m.group(2) or "").strip(), m.group(3)
            add_prefixed(name + (f" {attr}" if attr else ""), content)
        else:
            add_description(b)

    pdf.output(OUT)
    print("PDF written:", OUT)


if __name__ == "__main__":
    build()
