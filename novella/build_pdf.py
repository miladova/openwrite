#!/usr/bin/env python3
"""Typeset The Price of Ashes as a bookmarked trade-paperback PDF."""

from __future__ import annotations

import html
import random
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import inch
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent
CHAPTER_DIR = ROOT / "chapters"
FONT_DIR = ROOT / "assets" / "fonts"
OUTPUT = ROOT.parent / "output" / "The_Price_of_Ashes.pdf"
MANUSCRIPT = ROOT.parent / "output" / "The_Price_of_Ashes.md"

PAGE_W, PAGE_H = 6 * inch, 9 * inch
INNER = 0.78 * inch
OUTER = 0.66 * inch
TOP = 0.78 * inch
BOTTOM = 0.72 * inch
BODY_W = PAGE_W - INNER - OUTER

OXBLOOD = colors.HexColor("#471D24")
POMPEIAN = colors.HexColor("#7A3434")
GOLD = colors.HexColor("#B99A5F")
PALE_GOLD = colors.HexColor("#D6C397")
INK = colors.HexColor("#242020")
MUTED = colors.HexColor("#756965")
PAPER = colors.HexColor("#FBF8F1")

pdfmetrics.registerFont(TTFont("Crimson", str(FONT_DIR / "CrimsonText-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Crimson-Italic", str(FONT_DIR / "CrimsonText-Italic.ttf")))
pdfmetrics.registerFont(TTFont("Crimson-Semibold", str(FONT_DIR / "CrimsonText-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("Crimson-Bold", str(FONT_DIR / "CrimsonText-Bold.ttf")))
pdfmetrics.registerFontFamily(
    "Crimson",
    normal="Crimson",
    bold="Crimson-Bold",
    italic="Crimson-Italic",
    boldItalic="Crimson-Bold",
)


class SectionMarker(Flowable):
    def __init__(self, title: str, key: str, level: int, toc: bool = True):
        super().__init__()
        self.width = self.height = 0
        self.title = title
        self.toc_title = title
        self.key = key
        self.level = level
        self.toc = toc

    def draw(self):
        pass


class StartBody(Flowable):
    def __init__(self):
        super().__init__()
        self.width = self.height = 0

    def draw(self):
        pass


class BookDocTemplate(BaseDocTemplate):
    def beforeDocument(self):
        self.body_start = None
        self.current_chapter = ""
        self._bookmark_counter = 0

    def afterFlowable(self, flowable):
        if isinstance(flowable, StartBody):
            self.body_start = self.page + 1
            return
        if not isinstance(flowable, SectionMarker):
            return
        self.current_chapter = flowable.title
        self.canv.bookmarkPage(flowable.key)
        self.canv.addOutlineEntry(flowable.toc_title, flowable.key, flowable.level, closed=False)
        if flowable.toc:
            shown_page = self.page
            if self.body_start is not None:
                shown_page = self.page - self.body_start + 1
            self.notify("TOCEntry", (flowable.level, flowable.toc_title, shown_page, flowable.key))


def tracked_text(canvas, x, y, text, font="Crimson-Semibold", size=7.5, tracking=0.8,
                 color=MUTED, align="left"):
    canvas.saveState()
    canvas.setFillColor(color)
    obj = canvas.beginText()
    obj.setFont(font, size)
    obj.setCharSpace(tracking)
    width = pdfmetrics.stringWidth(text, font, size) + max(0, len(text) - 1) * tracking
    if align == "right":
        x -= width
    elif align == "center":
        x -= width / 2
    obj.setTextOrigin(x, y)
    obj.textOut(text)
    canvas.drawText(obj)
    canvas.restoreState()
    return width


def draw_cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(OXBLOOD)
    canvas.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(0.65)
    canvas.rect(0.34 * inch, 0.34 * inch, PAGE_W - 0.68 * inch, PAGE_H - 0.68 * inch,
                stroke=1, fill=0)
    canvas.setLineWidth(0.25)
    canvas.rect(0.40 * inch, 0.40 * inch, PAGE_W - 0.80 * inch, PAGE_H - 0.80 * inch,
                stroke=1, fill=0)

    rng = random.Random(79)
    for _ in range(74):
        x = rng.uniform(0.55 * inch, PAGE_W - 0.55 * inch)
        y = rng.uniform(0.65 * inch, PAGE_H - 0.65 * inch)
        r = rng.uniform(0.25, 0.85)
        canvas.setFillColor(colors.Color(0.78, 0.67, 0.48, alpha=rng.uniform(0.12, 0.34)))
        canvas.circle(x, y, r, stroke=0, fill=1)

    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(0.6)
    canvas.line(1.55 * inch, 6.78 * inch, PAGE_W - 1.55 * inch, 6.78 * inch)
    tracked_text(canvas, PAGE_W / 2, 7.12 * inch, "ROME  ·  AD 112", size=9,
                 tracking=2.1, color=PALE_GOLD, align="center")

    canvas.setFillColor(PAPER)
    canvas.setFont("Crimson-Semibold", 34)
    canvas.drawCentredString(PAGE_W / 2, 5.62 * inch, "THE PRICE")
    canvas.drawCentredString(PAGE_W / 2, 5.04 * inch, "OF ASHES")
    tracked_text(canvas, PAGE_W / 2, 4.45 * inch, "A  N O V E L L A", size=9,
                 tracking=1.7, color=PALE_GOLD, align="center")

    canvas.setStrokeColor(GOLD)
    canvas.line(2.50 * inch, 3.95 * inch, 3.50 * inch, 3.95 * inch)
    canvas.setFillColor(GOLD)
    canvas.circle(PAGE_W / 2, 3.95 * inch, 1.7, stroke=0, fill=1)

    canvas.setFont("Crimson-Italic", 11)
    canvas.setFillColor(PALE_GOLD)
    canvas.drawCentredString(PAGE_W / 2, 2.10 * inch, "What is buried is not always dead.")
    canvas.restoreState()


def page_frame(doc, template_kind):
    physical = doc.page + 1
    is_recto = physical % 2 == 1
    left = INNER if is_recto else OUTER
    frame = Frame(
        left,
        BOTTOM,
        BODY_W,
        PAGE_H - TOP - BOTTOM,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="text",
    )
    doc.pageTemplate.frames = [frame]


def before_page(canvas, doc):
    kind = getattr(doc.pageTemplate, "kind", "front")
    if kind != "cover":
        page_frame(doc, kind)


def draw_page(canvas, doc):
    kind = getattr(doc.pageTemplate, "kind", "front")
    if kind == "cover":
        draw_cover(canvas, doc)
        return
    canvas.saveState()
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    canvas.restoreState()

    if kind == "front":
        return

    if doc.body_start is None:
        return
    number = doc.page - doc.body_start + 1
    is_recto = number % 2 == 1
    left = INNER if is_recto else OUTER
    right = PAGE_W - (OUTER if is_recto else INNER)

    canvas.saveState()
    canvas.setFillColor(MUTED)
    canvas.setFont("Crimson", 9)
    if kind in {"chapter", "part"}:
        canvas.drawCentredString(PAGE_W / 2, 0.38 * inch, str(number))
    else:
        if is_recto:
            canvas.drawRightString(right, 0.38 * inch, str(number))
            tracked_text(canvas, right, PAGE_H - 0.43 * inch,
                         doc.current_chapter.upper(), size=7.2, tracking=0.55,
                         color=MUTED, align="right")
        else:
            canvas.drawString(left, 0.38 * inch, str(number))
            tracked_text(canvas, left, PAGE_H - 0.43 * inch,
                         "THE PRICE OF ASHES", size=7.2, tracking=0.75,
                         color=MUTED, align="left")
        canvas.setStrokeColor(colors.HexColor("#C8BCB0"))
        canvas.setLineWidth(0.35)
        canvas.line(left, PAGE_H - 0.53 * inch, right, PAGE_H - 0.53 * inch)
    canvas.restoreState()


def make_template(kind, doc):
    frame = Frame(INNER, BOTTOM, BODY_W, PAGE_H - TOP - BOTTOM, id="text",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    template = PageTemplate(id=kind, frames=[frame], onPage=draw_page)
    template.beforePage = before_page
    template.kind = kind
    if kind == "chapter":
        template.autoNextPageTemplate = "body"
    return template


def styles():
    ss = getSampleStyleSheet()
    return {
        "body": ParagraphStyle(
            "NovelBody", parent=ss["BodyText"], fontName="Crimson", fontSize=11.15,
            leading=15.15, textColor=INK, alignment=TA_JUSTIFY,
            firstLineIndent=15, spaceBefore=0, spaceAfter=0,
            splitLongWords=False, allowWidows=0, allowOrphans=0,
        ),
        "first": ParagraphStyle(
            "NovelFirst", parent=ss["BodyText"], fontName="Crimson", fontSize=11.15,
            leading=15.15, textColor=INK, alignment=TA_JUSTIFY,
            firstLineIndent=0, spaceBefore=0, spaceAfter=0,
            splitLongWords=False, allowWidows=0, allowOrphans=0,
        ),
        "label": ParagraphStyle(
            "ChapterLabel", fontName="Crimson-Semibold", fontSize=9.2,
            leading=12, textColor=POMPEIAN, alignment=TA_CENTER,
            spaceAfter=11,
        ),
        "chapter": ParagraphStyle(
            "ChapterTitle", fontName="Crimson-Semibold", fontSize=21,
            leading=24, textColor=INK, alignment=TA_CENTER,
            spaceAfter=11,
        ),
        "part": ParagraphStyle(
            "PartTitle", fontName="Crimson-Semibold", fontSize=26,
            leading=30, textColor=INK, alignment=TA_CENTER,
            spaceAfter=12,
        ),
        "location": ParagraphStyle(
            "Location", fontName="Crimson-Italic", fontSize=10.2,
            leading=13, textColor=MUTED, alignment=TA_CENTER,
            spaceAfter=14,
        ),
        "front_title": ParagraphStyle(
            "FrontTitle", fontName="Crimson-Semibold", fontSize=29,
            leading=32, textColor=OXBLOOD, alignment=TA_CENTER,
        ),
        "front_sub": ParagraphStyle(
            "FrontSub", fontName="Crimson", fontSize=10,
            leading=15, textColor=MUTED, alignment=TA_CENTER,
        ),
        "small": ParagraphStyle(
            "Small", fontName="Crimson", fontSize=8.9,
            leading=12.6, textColor=MUTED, alignment=TA_LEFT,
        ),
        "contents_title": ParagraphStyle(
            "ContentsTitle", fontName="Crimson-Semibold", fontSize=22,
            leading=25, textColor=OXBLOOD, alignment=TA_LEFT,
            spaceAfter=14,
        ),
    }


S = styles()


def inline_markup(text: str) -> str:
    escaped = html.escape(text.strip(), quote=False)
    return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", escaped)


def ornament(width=0.48 * inch):
    class Ornament(Flowable):
        def __init__(self):
            super().__init__()
            self.width = BODY_W
            self.height = 18

        def draw(self):
            self.canv.setStrokeColor(GOLD)
            self.canv.setLineWidth(0.45)
            mid = BODY_W / 2
            y = 10
            self.canv.line(mid - width / 2, y, mid - 5, y)
            self.canv.line(mid + 5, y, mid + width / 2, y)
            self.canv.setFillColor(POMPEIAN)
            self.canv.circle(mid, y, 1.2, stroke=0, fill=1)

    return Ornament()


def chapter_opening(kind, title, location, key, level=1, toc=True):
    full_title = f"{kind.title()} · {title}"
    marker_title = full_title if kind in {"prologue", "epilogue"} else title
    marker = SectionMarker(marker_title, key, level, toc)
    marker.toc_title = full_title
    result = [marker, Spacer(1, 0.50 * inch)]
    result.append(Paragraph(kind.upper(), S["label"]))
    result.append(Paragraph(title, S["chapter"]))
    if location:
        result.append(Paragraph(location, S["location"]))
    result.append(ornament())
    result.append(Spacer(1, 0.16 * inch))
    return result


def part_opening(number, title, key):
    return [
        SectionMarker(f"Part {number} · {title}", key, 0, toc=True),
        Spacer(1, 1.65 * inch),
        Paragraph(f"PART {number}", S["label"]),
        Paragraph(title, S["part"]),
        Spacer(1, 0.12 * inch),
        ornament(width=0.70 * inch),
    ]


def parse_chapter(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    headings = []
    paragraphs = []
    buf = []
    for line in lines:
        if line.startswith("#"):
            if buf:
                paragraphs.append(" ".join(buf).strip())
                buf = []
            headings.append(line.lstrip("#").strip())
        elif not line.strip():
            if buf:
                paragraphs.append(" ".join(buf).strip())
                buf = []
        else:
            buf.append(line.strip())
    if buf:
        paragraphs.append(" ".join(buf).strip())
    return headings, paragraphs


def build_story():
    story = [Spacer(1, 1), NextPageTemplate("front"), PageBreak()]

    # Half-title/title page.
    story += [
        Spacer(1, 1.55 * inch),
        Paragraph("THE PRICE<br/>OF ASHES", S["front_title"]),
        Spacer(1, 0.30 * inch),
        tracked_paragraph("A  N O V E L L A"),
        Spacer(1, 0.38 * inch),
        ornament(width=0.72 * inch),
        Spacer(1, 1.35 * inch),
        Paragraph("ROME · AD 112", S["front_sub"]),
        NextPageTemplate("front"),
        PageBreak(),
    ]

    # Publication and content note.
    story += [
        Spacer(1, 2.65 * inch),
        Paragraph("<b>THE PRICE OF ASHES</b>", S["small"]),
        Spacer(1, 7),
        Paragraph("A work of historical fiction. The principal characters are fictional; "
                  "the history of Rome forms the ground beneath their invented lives.", S["small"]),
        Spacer(1, 13),
        Paragraph("<b>Mature content</b><br/>This novella contains explicit sexual intimacy, "
                  "graphic violence, sexual exploitation, miscarriage, and the deaths of children. "
                  "All explicit sexual scenes involve consenting adults; the narrative also refers "
                  "to past coercion.", S["small"]),
        Spacer(1, 16),
        Paragraph("First edition · 2026", S["small"]),
        NextPageTemplate("front"),
        PageBreak(),
    ]

    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle(
            "TOCPart", fontName="Crimson-Semibold", fontSize=10, leading=15,
            leftIndent=0, firstLineIndent=0, textColor=OXBLOOD,
            spaceBefore=5, spaceAfter=0,
        ),
        ParagraphStyle(
            "TOCChapter", fontName="Crimson", fontSize=9.8, leading=14.2,
            leftIndent=16, firstLineIndent=0, textColor=INK,
            spaceBefore=0, spaceAfter=0,
        ),
    ]
    toc.dotsMinLevel = 0
    story += [Paragraph("Contents", S["contents_title"]), toc]

    chapter_files = sorted(CHAPTER_DIR.glob("*.md"))
    chapter_number = 0
    part_number = None
    body_marker_added = False
    pending_part = None
    bookmark_index = 0

    for path in chapter_files:
        headings, paragraphs = parse_chapter(path)
        if headings and headings[0].startswith("PART "):
            pending_part = (headings[0].split()[-1], headings[1])
            headings = headings[2:]
        kind = headings[0]
        title = headings[1]
        location = headings[2] if len(headings) > 2 else ""

        if pending_part:
            number, part_title = pending_part
            bookmark_index += 1
            story += [NextPageTemplate("part"), PageBreak()]
            story += part_opening(number, part_title, f"section-{bookmark_index}")
            pending_part = None
            # The chapter follows the part leaf.
            story += [NextPageTemplate("chapter"), PageBreak()]
        else:
            story += [NextPageTemplate("chapter")]
            if not body_marker_added:
                story += [StartBody()]
                body_marker_added = True
            story += [PageBreak()]

        bookmark_index += 1
        if kind == "CHAPTER":
            chapter_number += 1
            level = 1
        elif kind in {"PROLOGUE", "EPILOGUE"}:
            level = 0
        else:
            level = 1
        story += chapter_opening(kind, title, location, f"section-{bookmark_index}", level=level)

        # Balance two endings that otherwise strand a few lines on a final leaf.
        end_blocks = {"CHAPTER EIGHT": 10, "CHAPTER THIRTEEN": 6}
        tail_count = end_blocks.get(kind, 0)
        regular = paragraphs[:-tail_count] if tail_count else paragraphs
        tail = paragraphs[-tail_count:] if tail_count else []
        for idx, text in enumerate(regular):
            story.append(Paragraph(inline_markup(text), S["first"] if idx == 0 else S["body"]))
        if tail:
            story.append(KeepTogether([
                Paragraph(inline_markup(text), S["body"]) for text in tail
            ]))

    return story


def tracked_paragraph(text):
    style = ParagraphStyle("Tracked", parent=S["front_sub"], fontName="Crimson-Semibold",
                           fontSize=9.2, leading=13, textColor=MUTED, alignment=TA_CENTER)
    return Paragraph(text, style)


def combine_manuscript():
    parts = ["# THE PRICE OF ASHES", "", "*A Novella*", "", "ROME · AD 112", ""]
    for path in sorted(CHAPTER_DIR.glob("*.md")):
        parts.append(path.read_text(encoding="utf-8").strip())
        parts.append("")
    MANUSCRIPT.write_text("\n".join(parts), encoding="utf-8")


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    combine_manuscript()
    doc = BookDocTemplate(
        str(OUTPUT), pagesize=(PAGE_W, PAGE_H),
        leftMargin=INNER, rightMargin=OUTER, topMargin=TOP, bottomMargin=BOTTOM,
        title="The Price of Ashes",
        subject="An adult historical-fiction novella set in Rome, AD 112",
        creator="Arena Agent Mode",
    )
    doc.addPageTemplates([
        make_template("cover", doc),
        make_template("front", doc),
        make_template("body", doc),
        make_template("chapter", doc),
        make_template("part", doc),
    ])
    doc.multiBuild(build_story())
    print(OUTPUT)
    print(MANUSCRIPT)


if __name__ == "__main__":
    main()
