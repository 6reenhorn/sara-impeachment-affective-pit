"""Build the CS412 Week 14 PIT 13-slide USTP-templated PowerPoint presentation.

Generates ``deliverables/CS412_PIT_Presentation.pptx`` directly on top of the
official USTP 20.000" x 11.250" template (``src/06_deliverables/ustp_template.pptx``)
with clean slide cloning (remapping all embedded image relationships), USTP Navy
& Gold visual harmony, concise scannable slide copy, aspect-ratio-preserving
chart embedding via ``PIL.Image``, sequential ``02``..``13`` footers, and
5-member presenter speaker notes across all 13 slides.
"""

import copy
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt


# ---------------------------------------------------------------------------
# Paths & Canvas Constants (20.000" x 11.250" USTP Template)
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parents[2]
DELIVERABLES_DIR = ROOT_DIR / "deliverables"
CHARTS_DIR = DELIVERABLES_DIR / "charts"
TEMPLATE_PPTX = Path(__file__).resolve().parent / "ustp_template.pptx"
OUTPUT_PPTX = DELIVERABLES_DIR / "CS412_PIT_Presentation.pptx"

SAFE_LEFT = Inches(0.55)
SAFE_TOP = Inches(2.25)
SAFE_W = Inches(18.90)     # 0.55" .. 19.45"
SAFE_H = Inches(8.00)      # 2.25" .. 10.25"

FONT_FAMILY = "Calibri"

# USTP Color Harmony Palette
USTP_NAVY = RGBColor(0x1A, 0x18, 0x51)      # #1A1851
USTP_NAVY_DEEP = RGBColor(0x12, 0x10, 0x3B) # #12103B
USTP_GOLD = RGBColor(0xFC, 0xB3, 0x15)      # #FCB315
USTP_GOLD_SOFT = RGBColor(0xFE, 0xF7, 0xE0) # #FEF7E0
CANVAS = RGBColor(0xF4, 0xF5, 0xF7)         # #F4F5F7
WHITE = RGBColor(0xFF, 0xFF, 0xFF)          # #FFFFFF
ALT_ROW = RGBColor(0xF1, 0xF5, 0xF9)        # #F1F5F9
SOFT_NAVY = RGBColor(0xEE, 0xF0, 0xF8)      # #EEF0F8
SOFT_RED = RGBColor(0xFD, 0xF2, 0xF2)       # #FDF2F2
SOFT_TEAL = RGBColor(0xEC, 0xFD, 0xF5)      # #ECFDF5
BORDER = RGBColor(0xCB, 0xD5, 0xE1)         # #CBD5E1
DIVIDER = RGBColor(0xE2, 0xE8, 0xF0)        # #E2E8F0

TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)      # #1E293B
TEXT_SUB = RGBColor(0x33, 0x41, 0x55)       # #334155
TEXT_SLATE = RGBColor(0x47, 0x55, 0x69)     # #475569
TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)     # #64748B
LIGHT_SLATE = RGBColor(0xCB, 0xD5, 0xE1)    # #CBD5E1

# Semantic Chart Accents
NEG_RED = RGBColor(0xD6, 0x45, 0x50)        # #D64550
NEU_GRAY = RGBColor(0x64, 0x74, 0x8B)       # #64748B
POS_TEAL = RGBColor(0x2A, 0x9D, 0x8F)       # #2A9D8F

REL_NS_PREFIX = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


# ---------------------------------------------------------------------------
# Template Cloning & Chrome Helpers
# ---------------------------------------------------------------------------
def clone_template_slide(prs, src_slide):
    """Clone a template slide's background, shapes, and embedded media rels cleanly."""
    new_slide = prs.slides.add_slide(src_slide.slide_layout)

    # Copy explicit <p:bg> so the USTP canvas fill matches identically
    src_csld = src_slide._element.cSld
    dst_csld = new_slide._element.cSld
    src_bg = src_csld.find(qn("p:bg"))
    if src_bg is not None:
        existing_bg = dst_csld.find(qn("p:bg"))
        if existing_bg is not None:
            dst_csld.remove(existing_bg)
        dst_csld.insert(0, copy.deepcopy(src_bg))

    # Copy every non-slideLayout relationship (e.g. USTP logo image part) and record rId map
    rid_map = {}
    for old_rid, rel in src_slide.part.rels.items():
        if rel.reltype == RT.SLIDE_LAYOUT:
            continue
        if rel.is_external:
            new_rid = new_slide.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
        else:
            new_rid = new_slide.part.relate_to(rel.target_part, rel.reltype)
        rid_map[old_rid] = new_rid

    # Deep-copy all shapes from source spTree and remap all r:* attributes (r:embed, r:link, r:id)
    dst_sp_tree = new_slide.shapes._spTree
    for child in list(src_slide.shapes._spTree):
        tag = child.tag.split("}")[-1]
        if tag in ("nvGrpSpPr", "grpSpPr"):
            continue
        cloned_el = copy.deepcopy(child)
        for node in cloned_el.iter():
            for attr_name in list(node.attrib.keys()):
                if attr_name.startswith(REL_NS_PREFIX):
                    old_val = node.attrib[attr_name]
                    if old_val in rid_map:
                        node.attrib[attr_name] = rid_map[old_val]
        dst_sp_tree.append(cloned_el)

    return new_slide


def _reset_textbox_paragraph(tf, text, font_size, color, align, bold=True, valign=MSO_ANCHOR.MIDDLE):
    """Clear template paragraph XML (including fixed spcPts line spacing) and write clean text."""
    # Remove any extra paragraphs
    txBody = tf._txBody
    for p_el in list(txBody.findall(qn("a:p")))[1:]:
        txBody.remove(p_el)

    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    # Clear <a:spAutoFit/> so box dimensions stay strictly bounded
    body_pr = txBody.find(qn("a:bodyPr"))
    if body_pr is not None:
        for af in list(body_pr.findall(qn("a:spAutoFit"))):
            body_pr.remove(af)

    p = tf.paragraphs[0]
    p_el = p._p
    # Remove old runs, field elements, and paragraph properties like fixed lnSpc
    for child in list(p_el):
        p_el.remove(child)

    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_FAMILY
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color


def configure_content_chrome(slide, title_text, slide_num):
    """Update USTP header title (single line, <=38 chars) and sequential slide number (02..13)."""
    if len(title_text) > 38:
        raise ValueError(f"Header title exceeds 38 chars ({len(title_text)}): {title_text!r}")

    header_box = None
    num_box = None
    for sh in slide.shapes:
        if sh.name == "TextBox 40":
            header_box = sh
        elif sh.name == "TextBox 39":
            num_box = sh

    # Header Title inside top Navy bar (0.00"..1.67"), well above Gold bar (1.78")
    if header_box is None:
        header_box = slide.shapes.add_textbox(Inches(0.40), Inches(0.32), Inches(15.00), Inches(0.95))
    else:
        header_box.left = Inches(0.40)
        header_box.top = Inches(0.32)
        header_box.width = Inches(15.00)
        header_box.height = Inches(0.95)
    header_size = 38 if len(title_text) >= 32 else 40
    _reset_textbox_paragraph(
        header_box.text_frame,
        title_text,
        font_size=header_size,
        color=WHITE,
        align=PP_ALIGN.LEFT,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # Bottom-right slide number strictly inside 20.00" canvas (18.85" + 1.05" = 19.90")
    if num_box is None:
        num_box = slide.shapes.add_textbox(Inches(18.85), Inches(10.72), Inches(1.05), Inches(0.43))
    else:
        num_box.left = Inches(18.85)
        num_box.top = Inches(10.72)
        num_box.width = Inches(1.05)
        num_box.height = Inches(0.43)
    _reset_textbox_paragraph(
        num_box.text_frame,
        f"{slide_num:02d}",
        font_size=24,
        color=USTP_NAVY,
        align=PP_ALIGN.CENTER,
        bold=True,
        valign=MSO_ANCHOR.MIDDLE,
    )


# ---------------------------------------------------------------------------
# Layout & Typography Primitives
# ---------------------------------------------------------------------------
def add_rect(
    slide,
    left,
    top,
    width,
    height,
    fill_color=None,
    border_color=None,
    border_pt=1.0,
    rounded=False,
    corner_radius=0.04,
):
    """Draw a clean rectangle or rounded rectangle."""
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    if rounded:
        shape.adjustments[0] = corner_radius
    if fill_color is not None:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    return shape


def add_card(
    slide,
    left,
    top,
    width,
    height,
    fill_color=WHITE,
    border_color=BORDER,
    top_accent=None,
    left_accent=None,
    accent_thickness=Inches(0.09),
):
    """Draw a clean white/tinted card with subtle border and optional top or left accent bar."""
    card = add_rect(slide, left, top, width, height, fill_color=fill_color, border_color=border_color, border_pt=1.0)
    if top_accent is not None:
        add_rect(slide, left, top, width, accent_thickness, fill_color=top_accent)
    if left_accent is not None:
        add_rect(slide, left, top, accent_thickness, height, fill_color=left_accent)
    return card


def add_textbox(
    slide,
    left,
    top,
    width,
    height,
    text="",
    font_size=16,
    bold=False,
    italic=False,
    color=TEXT_DARK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    line_spacing=1.18,
):
    """Add a textbox with predictable margins and wrapping."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tb.name = f"ContentTextBox {tb.shape_id}"
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)

    lines = str(text).split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = FONT_FAMILY
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    left,
    top,
    width,
    height,
    items,
    font_size=17,
    color=TEXT_DARK,
    prefix_color=USTP_NAVY,
    space_after=10,
    line_spacing=1.18,
    bullet_char="\u2022 ",
):
    """Add scannable bullets where each item is either str or (bold_prefix, rest)."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tb.name = f"ContentTextBox {tb.shape_id}"
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)

    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing

        if isinstance(item, tuple):
            prefix, rest = item
            r1 = p.add_run()
            r1.text = f"{bullet_char}{prefix}"
            r1.font.name = FONT_FAMILY
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = prefix_color

            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_FAMILY
            r2.font.size = Pt(font_size)
            r2.font.bold = False
            r2.font.color.rgb = color
        else:
            r1 = p.add_run()
            r1.text = f"{bullet_char}{item}"
            r1.font.name = FONT_FAMILY
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = color
    return tb


def add_kpi_card(slide, left, top, width, height, value, label, sublabel, accent_color=USTP_NAVY, value_color=None):
    """Draw a wide KPI card (>=4.2" wide) with non-wrapping 48pt metric."""
    val_col = value_color if value_color is not None else accent_color
    add_card(slide, left, top, width, height, fill_color=WHITE, border_color=BORDER, top_accent=accent_color)
    add_textbox(
        slide,
        left + Inches(0.14),
        top + Inches(0.22),
        width - Inches(0.28),
        Inches(0.82),
        text=value,
        font_size=46,
        bold=True,
        color=val_col,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
        line_spacing=1.0,
    )
    add_textbox(
        slide,
        left + Inches(0.14),
        top + Inches(1.10),
        width - Inches(0.28),
        Inches(0.40),
        text=label,
        font_size=17,
        bold=True,
        color=USTP_NAVY,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        left + Inches(0.14),
        top + Inches(1.52),
        width - Inches(0.28),
        Inches(0.38),
        text=sublabel,
        font_size=13.5,
        color=TEXT_MUTED,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )


def add_image_fit(slide, img_path, box_left, box_top, box_width, box_height):
    """Embed a PNG inside a target bounding box preserving exact PIL aspect ratio."""
    img_path = Path(img_path)
    if not img_path.exists():
        raise FileNotFoundError(f"Chart image not found: {img_path}")
    with Image.open(img_path) as im:
        px_w, px_h = im.size

    box_w_in = box_width / Inches(1)
    box_h_in = box_height / Inches(1)
    scale = min(box_w_in / px_w, box_h_in / px_h)
    draw_w = Inches(px_w * scale)
    draw_h = Inches(px_h * scale)
    draw_left = box_left + (box_width - draw_w) / 2
    draw_top = box_top + (box_height - draw_h) / 2
    return slide.shapes.add_picture(str(img_path), draw_left, draw_top, width=draw_w, height=draw_h)


def add_table(
    slide,
    left,
    top,
    width,
    height,
    headers,
    rows,
    col_widths,
    font_size=14.5,
    header_font_size=15.5,
    col_aligns=None,
    highlight_row_idx=None,
    highlight_fill=SOFT_TEAL,
    highlight_text_color=USTP_NAVY,
    bold_first_col=True,
):
    """Add a clean USTP-styled data table."""
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    table = table_shape.table

    for c_idx, w in enumerate(col_widths):
        table.columns[c_idx].width = w

    def _fmt(cell, text, fsize, is_bold, fg, bg, align):
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.10)
        cell.margin_top = Inches(0.04)
        cell.margin_bottom = Inches(0.04)
        tf = cell.text_frame
        tf.word_wrap = True
        lines = str(text).split("\n")
        for li, line in enumerate(lines):
            p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = 1.08
            run = p.add_run()
            run.text = line
            run.font.name = FONT_FAMILY
            run.font.size = Pt(fsize)
            run.font.bold = is_bold
            run.font.color.rgb = fg

    for c_idx, h_text in enumerate(headers):
        align = col_aligns[c_idx] if col_aligns else PP_ALIGN.LEFT
        _fmt(table.cell(0, c_idx), h_text, header_font_size, True, WHITE, USTP_NAVY, align)

    for r_idx, row in enumerate(rows):
        is_hl = highlight_row_idx is not None and r_idx == highlight_row_idx
        bg = highlight_fill if is_hl else (ALT_ROW if r_idx % 2 == 1 else WHITE)
        for c_idx, val in enumerate(row):
            align = col_aligns[c_idx] if col_aligns else PP_ALIGN.LEFT
            is_bold = is_hl or (bold_first_col and c_idx == 0)
            fg = highlight_text_color if is_hl else TEXT_DARK
            _fmt(table.cell(r_idx + 1, c_idx), val, font_size, is_bold, fg, bg, align)
    return table_shape


def set_notes(slide, notes_text):
    """Attach presenter speaker notes to a slide."""
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = notes_text.strip()


# ---------------------------------------------------------------------------
# Slide Builders (Slides 1 to 13)
# ---------------------------------------------------------------------------
def build_slide_01(slide):
    """Slide 1: USTP Title Page (preserves CITC/CS/USTP logos & Group 36 footer)."""
    # Main Title (clears top logos y<=2.48" and diagonal right stripe x>=13.35" at y=5.55")
    add_textbox(
        slide,
        Inches(0.55),
        Inches(2.65),
        Inches(12.40),
        Inches(2.90),
        text=(
            "Public Sentiment & Affective Analysis\n"
            "of VP Sara Duterte's Impeachment Trial\n"
            "(YouTube & Reddit)"
        ),
        font_size=44,
        bold=True,
        color=USTP_NAVY,
        line_spacing=1.14,
    )

    # Subtle USTP Gold accent bar between title and subtitle
    add_rect(slide, Inches(0.55), Inches(5.65), Inches(3.20), Inches(0.08), fill_color=USTP_GOLD)

    # Subtitle (right edge 0.55 + 11.90 = 12.45" clears diagonal stripe x=12.55" at y=6.95")
    add_textbox(
        slide,
        Inches(0.55),
        Inches(5.85),
        Inches(11.90),
        Inches(1.10),
        text="Benchmarking English Lexicons (VADER, TextBlob, AFINN) vs. Supervised TF-IDF ML",
        font_size=21,
        bold=False,
        color=TEXT_SUB,
        line_spacing=1.22,
    )

    # Course / Instructor / Date line (right edge 0.55 + 11.45 = 12.00" clears stripe x=12.10" at y=7.75")
    add_textbox(
        slide,
        Inches(0.55),
        Inches(7.15),
        Inches(11.45),
        Inches(0.60),
        text="CS412 \u2014 Affective Computing  |  Love Jhoye M. Raboy, PhD  |  December 2026",
        font_size=16,
        bold=True,
        color=TEXT_SLATE,
    )

    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 1/13]
Good day Dr. Raboy and classmates. We are Group 5 of BSCS 4A—Glenn Mark Anino, Den Jester Antonio, John Jaybird Casia, John Cyril Espina, and Sophia Marie Flores—presenting our CS412 Affective Computing PIT on Public Sentiment and Affective Analysis of VP Sara Duterte's 2026 Senate Impeachment Trial across YouTube and Reddit.
In this study, we collected and analyzed 11,969 real Filipino social media comments to benchmark three standalone English sentiment lexicons—VADER, TextBlob, and AFINN—against supervised TF-IDF machine learning trained on a 5-member Human Gold Standard.""",
    )


def build_slide_02(slide):
    """Slide 2: Introduction."""
    configure_content_chrome(slide, "Introduction", 2)

    # Top 2 crisp cards side-by-side
    card_w = Inches(9.25)
    card_h = Inches(4.20)
    card_y = Inches(2.32)

    # Left Card: Domain Context
    add_card(slide, SAFE_LEFT, card_y, card_w, card_h, top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.28),
        card_y + Inches(0.24),
        card_w - Inches(0.56),
        Inches(0.48),
        text="Domain Context",
        font_size=22,
        bold=True,
        color=USTP_NAVY,
    )
    add_bullets(
        slide,
        SAFE_LEFT + Inches(0.28),
        card_y + Inches(0.84),
        card_w - Inches(0.56),
        Inches(3.15),
        [
            ("2026 Impeachment Trial: ", "Polarizing Senate proceedings sparked intense Philippine national debate."),
            ("Dual Platforms: ", "YouTube news audiences (10 outlets) vs. Reddit r/Philippines live megathread."),
            ("Multilingual Reality: ", "89.6% non-pure-English (71.8% Tagalog, 11.7% Taglish, 6.1% Bisaya)."),
        ],
        font_size=18,
        space_after=16,
    )

    # Right Card: Affective Computing Lens
    right_x = SAFE_LEFT + card_w + Inches(0.40)
    add_card(slide, right_x, card_y, card_w, card_h, top_accent=USTP_GOLD)
    add_textbox(
        slide,
        right_x + Inches(0.28),
        card_y + Inches(0.24),
        card_w - Inches(0.56),
        Inches(0.48),
        text="Affective Computing Lens",
        font_size=22,
        bold=True,
        color=USTP_NAVY,
    )
    add_bullets(
        slide,
        right_x + Inches(0.28),
        card_y + Inches(0.84),
        card_w - Inches(0.56),
        Inches(3.15),
        [
            ("Civic Emotion Signals: ", "Tracks public anger, distrust, hope, and institutional support in real time."),
            ("Paralinguistic Text Cues: ", "ALL-CAPS, '!', and emojis serve as digital prosody signaling arousal."),
            ("Cultural Blind Spot: ", "Off-the-shelf English lexicons risk erasing Filipino outrage as 'Neutral'."),
        ],
        font_size=18,
        space_after=16,
    )

    # Full-width Navy + Gold Core Question Banner
    q_y = Inches(6.82)
    q_h = Inches(1.98)
    add_card(
        slide,
        SAFE_LEFT,
        q_y,
        SAFE_W,
        q_h,
        fill_color=USTP_NAVY,
        border_color=USTP_NAVY,
        left_accent=USTP_GOLD,
        accent_thickness=Inches(0.14),
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.36),
        q_y + Inches(0.20),
        Inches(6.00),
        Inches(0.36),
        text="CORE RESEARCH QUESTION",
        font_size=14,
        bold=True,
        color=USTP_GOLD,
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.36),
        q_y + Inches(0.60),
        SAFE_W - Inches(0.66),
        Inches(1.22),
        text=(
            "How accurately do English sentiment lexicons (VADER, TextBlob, AFINN) classify "
            "multilingual Filipino political comments compared to supervised TF-IDF ML trained "
            "on a 5-member Human Gold Standard?"
        ),
        font_size=21,
        bold=True,
        color=WHITE,
        line_spacing=1.22,
    )

    # Clean 1-line 5-Stage Pipeline Bar
    p_y = Inches(9.10)
    p_h = Inches(1.06)
    stages = [
        ("1. Ethical Mining", "14,110 raw"),
        ("2. Bilingual NLP", "11,969 clean"),
        ("3. Lexicon Audit", "VADER \u00b7 TB \u00b7 AFINN"),
        ("4. Gold + TF-IDF ML", "1,050 \u00b7 \u03ba=0.841"),
        ("5. Affective Synthesis", "Picard (1997)"),
    ]
    n_st = len(stages)
    arrow_w = Inches(0.34)
    box_w = (SAFE_W - arrow_w * (n_st - 1)) / n_st
    for idx, (st_title, st_sub) in enumerate(stages):
        sx = SAFE_LEFT + idx * (box_w + arrow_w)
        add_rect(slide, sx, p_y, box_w, p_h, fill_color=WHITE, border_color=USTP_NAVY, border_pt=1.2, rounded=True, corner_radius=0.10)
        add_textbox(
            slide,
            sx + Inches(0.10),
            p_y + Inches(0.14),
            box_w - Inches(0.20),
            Inches(0.42),
            text=st_title,
            font_size=15.5,
            bold=True,
            color=USTP_NAVY,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_textbox(
            slide,
            sx + Inches(0.10),
            p_y + Inches(0.56),
            box_w - Inches(0.20),
            Inches(0.36),
            text=st_sub,
            font_size=13.5,
            bold=False,
            color=TEXT_MUTED,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        if idx < n_st - 1:
            add_textbox(
                slide,
                sx + box_w,
                p_y + Inches(0.22),
                arrow_w,
                Inches(0.60),
                text="\u2192",
                font_size=22,
                bold=True,
                color=USTP_GOLD,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 2/13]
The 2026 Senate Impeachment Trial of VP Sara Duterte is one of the most polarizing constitutional events in Philippine politics, generating intense emotion across 10 YouTube news outlets and Reddit's r/Philippines.
Crucially, 89.6% of the clean comments are non-pure-English—71.8% Tagalog, 11.7% Taglish, and 6.1% Bisaya or other regional languages.
From an Affective Computing perspective, measuring civic emotion requires capturing both multilingual phrasing and paralinguistic cues like ALL-CAPS, exclamation marks, and emojis. This motivates our core research question: how well do standalone English sentiment lexicons (VADER, TextBlob, AFINN) perform compared to supervised TF-IDF machine learning grounded on a 5-member Human Gold Standard?""",
    )


def build_slide_03(slide):
    """Slide 3: Dataset & Ethical Collection."""
    configure_content_chrome(slide, "Dataset & Ethical Collection", 3)

    # Top: 4 Wide KPI Cards (each 4.48" wide -> zero mid-number wrapping)
    kpi_y = Inches(2.30)
    kpi_h = Inches(2.05)
    kpi_gap = Inches(0.326)
    kpi_w = (SAFE_W - 3 * kpi_gap) / 4  # 4.4805"

    kpis = [
        ("14,110", "Raw Comments", "12,779 YouTube + 1,331 Reddit", USTP_NAVY, USTP_NAVY),
        ("11,969", "Clean Comments", "12.0\u00d7 above 1,000 target", USTP_GOLD, USTP_NAVY),
        ("34", "Public Sources", "33 YT clips (10 outlets) + 1 Reddit", POS_TEAL, POS_TEAL),
        ("8,767", "Unique Users", "SHA-256 hashed (8,405 YT, 362 RD)", NEG_RED, NEG_RED),
    ]
    for idx, (val, lbl, sub, acc, vcol) in enumerate(kpis):
        kx = SAFE_LEFT + idx * (kpi_w + kpi_gap)
        add_kpi_card(slide, kx, kpi_y, kpi_w, kpi_h, val, lbl, sub, accent_color=acc, value_color=vcol)

    # Bottom Row
    bot_y = Inches(4.65)
    bot_h = Inches(5.55)

    # Bottom-left: Compact 5-row Top Sources table
    left_w = Inches(10.30)
    add_card(slide, SAFE_LEFT, bot_y, left_w, bot_h, top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.28),
        bot_y + Inches(0.22),
        left_w - Inches(0.56),
        Inches(0.45),
        text="Top Public Sources (n = 11,969 Clean Comments)",
        font_size=20,
        bold=True,
        color=USTP_NAVY,
    )
    src_headers = ["Source / Outlet", "Platform", "Clean Comments", "Share"]
    src_rows = [
        ["ABS-CBN News", "YouTube", "2,993", "25.0%"],
        ["UNTV News and Rescue", "YouTube", "2,819", "23.6%"],
        ["TV5 News Philippines", "YouTube", "2,510", "21.0%"],
        ["GMA News", "YouTube", "1,720", "14.4%"],
        ["r/Philippines (867) + 6 YT Outlets*", "RD + YT", "1,927", "16.1%"],
    ]
    add_table(
        slide,
        SAFE_LEFT + Inches(0.28),
        bot_y + Inches(0.80),
        left_w - Inches(0.56),
        Inches(3.75),
        src_headers,
        src_rows,
        [Inches(4.74), Inches(1.55), Inches(2.05), Inches(1.40)],
        font_size=15.5,
        header_font_size=16,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.28),
        bot_y + Inches(4.72),
        left_w - Inches(0.56),
        Inches(0.65),
        text="*Other outlets: NET25 (570), Rappler (208), Bilyonaryo News (149), Philstar (64), INQUIRER (39), ANC 24/7 (30).",
        font_size=13.5,
        italic=True,
        color=TEXT_MUTED,
    )

    # Bottom-right: Ethical Protocol (4 concise bullets)
    right_x = SAFE_LEFT + left_w + Inches(0.35)
    right_w = SAFE_W - left_w - Inches(0.35)  # 8.25"
    add_card(slide, right_x, bot_y, right_w, bot_h, fill_color=SOFT_NAVY, border_color=BORDER, top_accent=USTP_GOLD)
    add_textbox(
        slide,
        right_x + Inches(0.28),
        bot_y + Inches(0.22),
        right_w - Inches(0.56),
        Inches(0.45),
        text="Ethical Collection Protocol",
        font_size=20,
        bold=True,
        color=USTP_NAVY,
    )
    add_bullets(
        slide,
        right_x + Inches(0.28),
        bot_y + Inches(0.82),
        right_w - Inches(0.56),
        Inches(4.45),
        [
            ("Public Data Only: ", "Open PH news YouTube channels & public r/Philippines megathread (1uophc7); zero interaction."),
            ("SHA-256 User Hashes: ", "Author IDs one-way hashed for anti-spam capping (\u22645/user); zero usernames stored."),
            ("Inline PII Scrubbed: ", "All @handle and u/handle mentions stripped before saving deliverables."),
            ("Minimal Public Schema: ", "reddit_json/ gitignored; raw_comments.csv stores strictly 4 columns (platform, timestamp_utc, likes, text)."),
        ],
        font_size=16.5,
        space_after=16,
        bullet_char="\u2713 ",
    )

    set_notes(
        slide,
        """[Presenter: Den Jester Antonio | Slide 3/13]
Here is our dataset and ethical collection process. From 14,110 raw comments across 34 public sources—33 YouTube news clips spanning 10 major Philippine outlets plus the public r/Philippines impeachment megathread (1uophc7)—we retained 11,969 clean comments from 8,767 unique hashed users, exceeding the 1,000-comment minimum by 12 times.
ABS-CBN, UNTV, TV5, and GMA account for 84% of clean volume, complemented by r/Philippines (867 comments) and six additional news channels.
Ethically, we scraped only public pages with zero automated engagement, hashed author IDs via SHA-256 for anti-spam capping, scrubbed inline @ and u/ handles, gitignored raw reddit_json snapshots, and kept deliverables/raw_comments.csv restricted to four non-PII columns.""",
    )


def build_slide_04(slide):
    """Slide 4: Preprocessing Pipeline."""
    configure_content_chrome(slide, "Preprocessing Pipeline", 4)

    # Left Column (9.80" wide): Funnel Table + 3 NLP Bullets
    left_w = Inches(9.80)

    # Top-left: 5-row Funnel Table
    add_card(slide, SAFE_LEFT, Inches(2.30), left_w, Inches(4.32), top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(2.50),
        left_w - Inches(0.52),
        Inches(0.42),
        text="Unified NLP Cleaning Funnel (preprocessing_summary.txt)",
        font_size=19,
        bold=True,
        color=USTP_NAVY,
    )
    funnel_headers = ["Cleaning Stage", "Total", "YouTube", "Reddit"]
    funnel_rows = [
        ["0. Raw merged & PII-scrubbed", "14,110", "12,779", "1,331"],
        ["1. Strip HTML/URLs & empty", "13,888", "12,560", "1,328"],
        ["2. Exact normalized dedup", "13,573", "12,245", "1,328"],
        ["3. Keep \u2265 3 words", "12,903", "11,641", "1,262"],
        ["4. Cap \u2264 5/user (Final Clean)", "11,969", "11,102", "867"],
    ]
    add_table(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(3.04),
        left_w - Inches(0.52),
        Inches(3.38),
        funnel_headers,
        funnel_rows,
        [Inches(4.78), Inches(1.50), Inches(1.60), Inches(1.40)],
        font_size=14.5,
        header_font_size=15.5,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_row_idx=4,
    )

    # Bottom-left: 3 concise NLP bullets
    add_card(slide, SAFE_LEFT, Inches(6.86), left_w, Inches(3.34), top_accent=USTP_GOLD)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(7.06),
        left_w - Inches(0.52),
        Inches(0.42),
        text="Bilingual NLP Design Choices",
        font_size=19,
        bold=True,
        color=USTP_NAVY,
    )
    add_bullets(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(7.58),
        left_w - Inches(0.52),
        Inches(2.45),
        [
            ("Dual Text Views: ", "text_clean keeps CAPS, '!', and emojis for VADER; text_lemmatized feeds TF-IDF ML."),
            ("Negation Preservation: ", "EN+FIL stopwords removed while retaining not, hindi, di, wala, dili, huwag."),
            ("POS WordNet Lemmatization: ", "Normalizes English inflections (wasting \u2192 waste, bludgeoning \u2192 bludgeon); median 12 words."),
        ],
        font_size=16,
        space_after=11,
    )

    # Right Column (8.75" wide): 2 Real Before/After Transformation Cards
    right_x = SAFE_LEFT + left_w + Inches(0.35)
    right_w = SAFE_W - left_w - Inches(0.35)  # 8.75"

    # Example 1 Card
    ex1_y = Inches(2.30)
    ex1_h = Inches(3.82)
    add_card(slide, right_x, ex1_y, right_w, ex1_h, top_accent=POS_TEAL)
    add_textbox(
        slide,
        right_x + Inches(0.26),
        ex1_y + Inches(0.20),
        right_w - Inches(0.52),
        Inches(0.40),
        text="Before / After #1  |  YouTube \u00b7 English",
        font_size=18,
        bold=True,
        color=USTP_NAVY,
    )
    add_rect(slide, right_x + Inches(0.26), ex1_y + Inches(0.70), right_w - Inches(0.52), Inches(1.12), fill_color=ALT_ROW, border_color=BORDER)
    add_textbox(
        slide,
        right_x + Inches(0.40),
        ex1_y + Inches(0.78),
        right_w - Inches(0.80),
        Inches(0.96),
        text="BEFORE (text_clean):\n\"MAM CAN YOU PLEASE SPELL BLUDGEONING?!? \U0001f602\U0001f602\U0001f602...\"",
        font_size=15,
        color=TEXT_DARK,
        line_spacing=1.18,
    )
    add_rect(slide, right_x + Inches(0.26), ex1_y + Inches(1.98), right_w - Inches(0.52), Inches(0.95), fill_color=SOFT_TEAL, border_color=POS_TEAL)
    add_textbox(
        slide,
        right_x + Inches(0.40),
        ex1_y + Inches(2.06),
        right_w - Inches(0.80),
        Inches(0.78),
        text="AFTER (text_lemmatized):\n\"mam please spell bludgeon\"",
        font_size=15,
        bold=True,
        color=USTP_NAVY,
        line_spacing=1.18,
    )
    add_textbox(
        slide,
        right_x + Inches(0.26),
        ex1_y + Inches(3.06),
        right_w - Inches(0.52),
        Inches(0.62),
        text="Arousal cues (CAPS, '?!?', emojis) preserved for lexicons; POS lemmatizer maps bludgeoning \u2192 bludgeon.",
        font_size=14,
        italic=True,
        color=TEXT_MUTED,
    )

    # Example 2 Card
    ex2_y = Inches(6.36)
    ex2_h = Inches(3.84)
    add_card(slide, right_x, ex2_y, right_w, ex2_h, top_accent=NEG_RED)
    add_textbox(
        slide,
        right_x + Inches(0.26),
        ex2_y + Inches(0.20),
        right_w - Inches(0.52),
        Inches(0.40),
        text="Before / After #2  |  YouTube \u00b7 Taglish",
        font_size=18,
        bold=True,
        color=USTP_NAVY,
    )
    add_rect(slide, right_x + Inches(0.26), ex2_y + Inches(0.70), right_w - Inches(0.52), Inches(1.22), fill_color=ALT_ROW, border_color=BORDER)
    add_textbox(
        slide,
        right_x + Inches(0.40),
        ex2_y + Inches(0.76),
        right_w - Inches(0.80),
        Inches(1.10),
        text="BEFORE (text_clean):\n\"WASTING OF THE COURTS TIME, COUNCIL FOR THE DEFENSE. KAKA UMAY KAYO. WALA KAYONG DEFENSA. NAG THREAT ANG VP!!!\"",
        font_size=14,
        color=TEXT_DARK,
        line_spacing=1.15,
    )
    add_rect(slide, right_x + Inches(0.26), ex2_y + Inches(2.06), right_w - Inches(0.52), Inches(1.02), fill_color=SOFT_RED, border_color=NEG_RED)
    add_textbox(
        slide,
        right_x + Inches(0.40),
        ex2_y + Inches(2.12),
        right_w - Inches(0.80),
        Inches(0.90),
        text="AFTER (text_lemmatized):\n\"waste court time council defense kaka umay wala kayong defensa threat vp\"",
        font_size=14.5,
        bold=True,
        color=USTP_NAVY,
        line_spacing=1.15,
    )
    add_textbox(
        slide,
        right_x + Inches(0.26),
        ex2_y + Inches(3.18),
        right_w - Inches(0.52),
        Inches(0.56),
        text="Filipino negation 'wala' survives stopword removal; English verbs/nouns lemmatized.",
        font_size=14,
        italic=True,
        color=TEXT_MUTED,
    )

    set_notes(
        slide,
        """[Presenter: Sophia Marie Flores | Slide 4/13]
In Stage 2, our unified NLP cleaning funnel filtered 14,110 raw comments down to 11,969 clean comments via HTML/URL stripping, exact normalized deduplication, a minimum 3-word rule, and a cap of at most 5 comments per hashed user.
A key design decision is our dual-text architecture: text_clean preserves ALL-CAPS, exclamation marks, and emojis so VADER can score paralinguistic arousal, while text_lemmatized removes bilingual English and Filipino stopwords and runs POS-aware WordNet lemmatization for TF-IDF modeling.
Crucially, we explicitly retained English and Filipino negations—not, hindi, di, wala, dili, and huwag—as shown in Example 2 where 'wala' survives while 'wasting' and 'courts' normalize to 'waste' and 'court'.""",
    )


def build_slide_05(slide):
    """Slide 5: Lexicon Analysis: Scores & Samples."""
    configure_content_chrome(slide, "Lexicon Analysis: Scores & Samples", 5)

    # Left Card (8.70" wide): Distribution chart + 2 crisp bullets
    left_w = Inches(8.70)
    add_card(slide, SAFE_LEFT, Inches(2.30), left_w, Inches(7.90), top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.24),
        Inches(2.50),
        left_w - Inches(0.48),
        Inches(0.44),
        text="Full-Corpus Lexicon Distribution (n = 11,969)",
        font_size=19,
        bold=True,
        color=USTP_NAVY,
    )
    add_image_fit(
        slide,
        CHARTS_DIR / "lexicon_sentiment_distribution.png",
        SAFE_LEFT + Inches(0.20),
        Inches(3.04),
        left_w - Inches(0.40),
        Inches(4.85),
    )
    add_bullets(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(8.08),
        left_w - Inches(0.52),
        Inches(1.98),
        [
            ("Massive Neutral Inflation: ", "TextBlob 75.5%, AFINN 62.7%, and VADER 44.6% default to Neutral."),
            ("Negative Under-Detection: ", "Lexicons flag only 6.9%\u201318.2% Negative vs. 66.8% ML (70.4% Gold)."),
        ],
        font_size=16,
        space_after=10,
    )

    # Right Column (9.85" wide): 4-row Real Comment Table + Gold-accent Mocking-Emoji Callout
    right_x = SAFE_LEFT + left_w + Inches(0.35)
    right_w = SAFE_W - left_w - Inches(0.35)  # 9.85"

    add_card(slide, right_x, Inches(2.30), right_w, Inches(5.85), top_accent=USTP_GOLD)
    add_textbox(
        slide,
        right_x + Inches(0.26),
        Inches(2.50),
        right_w - Inches(0.52),
        Inches(0.44),
        text="Real Comment Scores (lexicon_results.csv vs. ML)",
        font_size=19,
        bold=True,
        color=USTP_NAVY,
    )

    samp_headers = ["Real Comment Snippet", "VADER", "TextBlob", "AFINN", "ML"]
    samp_rows = [
        [
            "1. \"The TRUTH WILL SET US FREE!!!! GOD BLESS\"",
            "+0.94\nPos",
            "+0.98\nPos",
            "+4\nPos",
            "Pos",
        ],
        [
            "2. \"Glaring as the sun that he is lying.\"",
            "-0.53\nNeg",
            "0.00\nNeu",
            "0\nNeu",
            "Neg",
        ],
        [
            "3. \"...nalulon na rin sila sa KASAMAAN.\"",
            "0.00\nNeu",
            "0.00\nNeu",
            "0\nNeu",
            "Neg",
        ],
        [
            "4. \"gusto nila ipamukha sa inyo na inutil kayo\U0001f602\"",
            "+0.44\nPos!",
            "0.00\nNeu",
            "0\nNeu",
            "Neg",
        ],
    ]
    add_table(
        slide,
        right_x + Inches(0.24),
        Inches(3.04),
        right_w - Inches(0.48),
        Inches(4.92),
        samp_headers,
        samp_rows,
        [Inches(4.85), Inches(1.18), Inches(1.22), Inches(1.10), Inches(1.02)],
        font_size=14.5,
        header_font_size=15,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        highlight_row_idx=3,
        highlight_fill=SOFT_RED,
        highlight_text_color=NEG_RED,
        bold_first_col=False,
    )

    # Gold-accent Callout explaining the Mocking-Emoji Trap
    add_card(
        slide,
        right_x,
        Inches(8.38),
        right_w,
        Inches(1.82),
        fill_color=USTP_GOLD_SOFT,
        border_color=USTP_GOLD,
        left_accent=NEG_RED,
        accent_thickness=Inches(0.14),
    )
    add_textbox(
        slide,
        right_x + Inches(0.32),
        Inches(8.52),
        right_w - Inches(0.56),
        Inches(0.40),
        text="The Mocking-Emoji Trap (Case 4)",
        font_size=18,
        bold=True,
        color=NEG_RED,
    )
    add_textbox(
        slide,
        right_x + Inches(0.32),
        Inches(8.98),
        right_w - Inches(0.56),
        Inches(1.08),
        text=(
            "Tagalog condemnation ('KASAMAAN', 'inutil kayo') scores 0.00 across English dictionaries\u2014"
            "and a single sarcastic \U0001f602 emoji tricks VADER into predicting +0.44 Positive!"
        ),
        font_size=16,
        color=TEXT_DARK,
        line_spacing=1.20,
    )

    set_notes(
        slide,
        """[Presenter: John Jaybird Casia | Slide 5/13]
In Stage 3, we scored all 11,969 clean comments with three standalone English lexicons: VADER, TextBlob, and AFINN.
On the left, all three massively over-predict Neutral—75.5% for TextBlob, 62.7% for AFINN, and 44.6% for VADER—while flagging only 6.9% to 18.2% Negative despite overwhelmingly critical commentary.
The real comments on the right show why. All tools agree on overt English praise ('The TRUTH WILL SET US FREE!!!! GOD BLESS'), and VADER catches 'lying' in Case 2. But strong Tagalog moral condemnation ('KASAMAAN') scores 0.00 Neutral everywhere, and in Case 4 a mocking laughing emoji flips the insult 'inutil kayo' into a +0.44 Positive score in VADER.""",
    )


def build_slide_06(slide):
    """Slide 6: Lexicon Limitation: English Blindness."""
    configure_content_chrome(slide, "Lexicon Limitation: English Blindness", 6)

    # Top Charts side-by-side: left 10.60", right 7.95"
    chart_y = Inches(2.30)
    chart_h = Inches(5.92)
    left_w = Inches(10.60)
    right_x = SAFE_LEFT + left_w + Inches(0.35)
    right_w = SAFE_W - left_w - Inches(0.35)  # 7.95"

    # Left Chart Card
    add_card(slide, SAFE_LEFT, chart_y, left_w, chart_h, top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.24),
        chart_y + Inches(0.18),
        left_w - Inches(0.48),
        Inches(0.42),
        text="Neutral Classification Rate by Language Bucket (%)",
        font_size=18.5,
        bold=True,
        color=USTP_NAVY,
    )
    add_image_fit(
        slide,
        CHARTS_DIR / "lexicon_neutral_by_language.png",
        SAFE_LEFT + Inches(0.20),
        chart_y + Inches(0.68),
        left_w - Inches(0.40),
        Inches(5.08),
    )

    # Right Chart Card
    add_card(slide, right_x, chart_y, right_w, chart_h, top_accent=NEG_RED)
    add_textbox(
        slide,
        right_x + Inches(0.24),
        chart_y + Inches(0.18),
        right_w - Inches(0.48),
        Inches(0.42),
        text="Inter-Lexicon Agreement & Cohen's \u03ba",
        font_size=18.5,
        bold=True,
        color=USTP_NAVY,
    )
    add_image_fit(
        slide,
        CHARTS_DIR / "lexicon_agreement_matrix.png",
        right_x + Inches(0.20),
        chart_y + Inches(0.68),
        right_w - Inches(0.40),
        Inches(5.08),
    )

    # Bottom 2-Card Takeaway Strip
    bot_y = Inches(8.48)
    bot_h = Inches(1.72)
    half_w = Inches(9.25)

    add_card(
        slide,
        SAFE_LEFT,
        bot_y,
        half_w,
        bot_h,
        fill_color=SOFT_RED,
        border_color=NEG_RED,
        left_accent=NEG_RED,
        accent_thickness=Inches(0.12),
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.30),
        bot_y + Inches(0.16),
        half_w - Inches(0.52),
        Inches(0.40),
        text="89.6% Non-Pure-English \u2192 51%\u201382% Tagalog Neutral Spike",
        font_size=17.5,
        bold=True,
        color=NEG_RED,
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.30),
        bot_y + Inches(0.62),
        half_w - Inches(0.52),
        Inches(0.95),
        text="Tagalog Neutrality jumps to 51.2% (VADER), 72.7% (AFINN), and 82.3% (TextBlob) vs. 25.3%\u201351.7% in English due to out-of-vocabulary words.",
        font_size=15.5,
        color=TEXT_DARK,
        line_spacing=1.18,
    )

    right_bot_x = SAFE_LEFT + half_w + Inches(0.40)
    add_card(
        slide,
        right_bot_x,
        bot_y,
        half_w,
        bot_h,
        fill_color=SOFT_NAVY,
        border_color=USTP_NAVY,
        left_accent=USTP_NAVY,
        accent_thickness=Inches(0.12),
    )
    add_textbox(
        slide,
        right_bot_x + Inches(0.30),
        bot_y + Inches(0.16),
        half_w - Inches(0.52),
        Inches(0.40),
        text="Low Inter-Lexicon Agreement: \u03ba = 0.29\u20130.48",
        font_size=17.5,
        bold=True,
        color=USTP_NAVY,
    )
    add_textbox(
        slide,
        right_bot_x + Inches(0.30),
        bot_y + Inches(0.62),
        half_w - Inches(0.52),
        Inches(0.95),
        text="Only 52.0% unanimous 3-way agreement (6,226 rows). TextBlob clean vs. lemma matches 95.2%, confirming dictionary OOV\u2014not cleaning\u2014drives failure.",
        font_size=15.5,
        color=TEXT_DARK,
        line_spacing=1.18,
    )

    set_notes(
        slide,
        """[Presenter: John Jaybird Casia | Slide 6/13]
These two diagnostic visuals pinpoint why English lexicons break down on Philippine civic discourse.
On the left, Neutral rates jump dramatically from pure English—where VADER is 25.3% Neutral—to Filipino/Tagalog, where Neutrality spikes to 51.2% for VADER, 72.7% for AFINN, and 82.3% for TextBlob, with Bisaya showing the exact same 45% to 76% Neutral inflation.
On the right, pairwise agreement among the three lexicons is weak: Cohen's kappa ranges from 0.290 to 0.477, with only 52.0% unanimous 3-way agreement. Because TextBlob's clean and lemmatized predictions match 95.2% of the time, we know dictionary out-of-vocabulary blindness—not preprocessing—causes this failure.""",
    )


def build_slide_07(slide):
    """Slide 7: Gold Standard & ML Setup."""
    configure_content_chrome(slide, "Gold Standard & ML Setup", 7)

    # Top: 3 Wide KPI Tiles (6.06" each -> spacious, zero wrapping)
    kpi_y = Inches(2.30)
    kpi_h = Inches(2.12)
    kpi_gap = Inches(0.36)
    kpi_w = (SAFE_W - 2 * kpi_gap) / 3  # 6.06"

    kpis = [
        ("1,050", "Stratified Gold Labels", "70.4% Neg (739) \u00b7 20.3% Neu (213) \u00b7 9.3% Pos (98)", USTP_NAVY, USTP_NAVY),
        ("\u03ba = 0.8409", "5-Rater Fleiss' Kappa", "Almost Perfect \u00b7 50 shared items \u00b7 0 ties", POS_TEAL, POS_TEAL),
        ("840 / 210", "Zero-Overlap Split", "80% Train / 20% Held-Out Test \u00b7 0 leakage", USTP_GOLD, USTP_NAVY),
    ]
    for idx, (val, lbl, sub, acc, vcol) in enumerate(kpis):
        kx = SAFE_LEFT + idx * (kpi_w + kpi_gap)
        add_kpi_card(slide, kx, kpi_y, kpi_w, kpi_h, val, lbl, sub, accent_color=acc, value_color=vcol)

    # Bottom: 2 Clean Side-by-Side Cards
    bot_y = Inches(4.74)
    bot_h = Inches(5.46)
    half_w = Inches(9.25)

    # Left Card: Why Native Annotation > Translation
    add_card(slide, SAFE_LEFT, bot_y, half_w, bot_h, top_accent=POS_TEAL)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.28),
        bot_y + Inches(0.26),
        half_w - Inches(0.56),
        Inches(0.48),
        text="Why Native Annotation > Translation",
        font_size=21,
        bold=True,
        color=USTP_NAVY,
    )
    add_bullets(
        slide,
        SAFE_LEFT + Inches(0.28),
        bot_y + Inches(0.92),
        half_w - Inches(0.56),
        Inches(4.25),
        [
            ("No Translation Distortion: ", "Preserves Philippine idioms, Taglish code-switching, and courtroom sarcasm lost in machine translation."),
            ("Zero Circular Bias: ", "Avoids pseudo-labeling with VADER; ground truth reflects genuine native comprehension."),
            ("High-Rigor 5-Rater Protocol: ", "250 rows/member (50 shared + 200 unique); pairwise \u03ba = 0.785\u20130.918 (90%\u201396% raw match)."),
        ],
        font_size=18,
        space_after=20,
    )

    # Right Card: TF-IDF + ML Pipeline
    right_x = SAFE_LEFT + half_w + Inches(0.40)
    add_card(slide, right_x, bot_y, half_w, bot_h, top_accent=USTP_NAVY)
    add_textbox(
        slide,
        right_x + Inches(0.28),
        bot_y + Inches(0.26),
        half_w - Inches(0.56),
        Inches(0.48),
        text="TF-IDF + Supervised ML Pipeline",
        font_size=21,
        bold=True,
        color=USTP_NAVY,
    )
    add_bullets(
        slide,
        right_x + Inches(0.28),
        bot_y + Inches(0.92),
        half_w - Inches(0.56),
        Inches(4.25),
        [
            ("TF-IDF Word N-Grams (1, 2): ", "sublinear_tf=True, max_features=10,000 fitted strictly inside training folds."),
            ("5-Fold Stratified GridSearchCV: ", "Tuned on 840 train rows optimizing Macro-F1 to counter 70.4% Negative skew."),
            ("Two Classical Baselines: ", "Balanced Logistic Regression (C=0.1, CV 0.527) & Multinomial NB (\u03b1=0.1, CV 0.463)."),
        ],
        font_size=18,
        space_after=20,
    )

    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 7/13]
To build a trustworthy ground truth without auto-translation errors or circular VADER pseudo-labels, all five members manually annotated 1,050 stratified comments covering all four language buckets.
Each member labeled 250 rows—50 shared calibration items plus 200 unique items—achieving a 5-rater Fleiss' kappa of 0.8409 ('Almost Perfect' under Landis & Koch), 90% to 96% pairwise agreement, and zero tie-breaks.
We enforced a leak-free 80/20 split (840 train, 210 held-out test, zero text overlap), extracted word 1-to-2-gram TF-IDF features strictly inside training folds, and tuned balanced Logistic Regression and Multinomial Naive Bayes via 5-fold stratified GridSearchCV targeting Macro-F1.""",
    )


def build_slide_08(slide):
    """Slide 8: ML Results: Confusion Matrices."""
    configure_content_chrome(slide, "ML Results: Confusion Matrices", 8)

    # Large Centered Confusion Matrix Card
    add_card(slide, SAFE_LEFT, Inches(2.30), SAFE_W, Inches(5.74), top_accent=USTP_NAVY)
    add_image_fit(
        slide,
        DELIVERABLES_DIR / "confusion_matrix.png",
        SAFE_LEFT + Inches(0.25),
        Inches(2.44),
        SAFE_W - Inches(0.50),
        Inches(5.48),
    )

    # Bottom 2 Crisp Takeaway Cards
    bot_y = Inches(8.26)
    bot_h = Inches(1.96)
    half_w = Inches(9.25)

    # Left: Multinomial NB
    add_card(
        slide,
        SAFE_LEFT,
        bot_y,
        half_w,
        bot_h,
        fill_color=SOFT_NAVY,
        border_color=USTP_NAVY,
        left_accent=USTP_NAVY,
        accent_thickness=Inches(0.12),
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.30),
        bot_y + Inches(0.16),
        half_w - Inches(0.52),
        Inches(0.42),
        text="Multinomial NB \u2014 Accuracy Leader (71.9%)",
        font_size=18.5,
        bold=True,
        color=USTP_NAVY,
    )
    add_bullets(
        slide,
        SAFE_LEFT + Inches(0.30),
        bot_y + Inches(0.64),
        half_w - Inches(0.52),
        Inches(1.22),
        [
            ("94.6% Negative Recall: ", "Captures 140/148 Negative rows \u2192 71.9% Accuracy & 0.665 Wtd-F1."),
            ("Minority Trade-off: ", "Only 26.3% Positive (5/19) & 14.0% Neutral recall (0.471 Macro-F1)."),
        ],
        font_size=15.5,
        space_after=6,
    )

    # Right: Logistic Regression (Balanced)
    right_x = SAFE_LEFT + half_w + Inches(0.40)
    add_card(
        slide,
        right_x,
        bot_y,
        half_w,
        bot_h,
        fill_color=SOFT_TEAL,
        border_color=POS_TEAL,
        left_accent=POS_TEAL,
        accent_thickness=Inches(0.12),
    )
    add_textbox(
        slide,
        right_x + Inches(0.30),
        bot_y + Inches(0.16),
        half_w - Inches(0.52),
        Inches(0.42),
        text="Logistic Regression (Balanced) \u2014 Best Macro-F1 (0.524)",
        font_size=18.5,
        bold=True,
        color=POS_TEAL,
    )
    add_bullets(
        slide,
        right_x + Inches(0.30),
        bot_y + Inches(0.64),
        half_w - Inches(0.52),
        Inches(1.22),
        [
            ("63.2% Positive Recall: ", "More than doubles MNB (12/19 vs. 5/19) via class_weight='balanced'."),
            ("Fairer Civic Balance: ", "64.8% Accuracy & 30.2% Neutral recall preserve minority positive voices."),
        ],
        font_size=15.5,
        space_after=6,
    )

    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 8/13]
Here are the confusion matrices on the identical 210-comment held-out test set.
Multinomial Naive Bayes achieves the highest raw accuracy at 71.9% and weighted F1 at 0.665 because it captures 94.6% of Negative comments (140 out of 148). However, it misses nearly three-quarters of Positive comments (26.3% recall) and 86% of Neutral comments.
Our primary model—Logistic Regression with balanced class weights—lifts Positive recall to 63.2% (12 of 19) and Neutral recall to 30.2%, achieving 0.524 Macro-F1 and ensuring minority civic support is not erased by the Negative majority.""",
    )


def build_slide_09(slide):
    """Slide 9: Head-to-Head: Lexicons vs. ML."""
    configure_content_chrome(slide, "Head-to-Head: Lexicons vs. ML", 9)

    # Left Card (10.20" wide): model_comparison_f1.png + Headline Callout
    left_w = Inches(10.20)
    add_card(slide, SAFE_LEFT, Inches(2.30), left_w, Inches(7.90), top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(2.50),
        left_w - Inches(0.52),
        Inches(0.44),
        text="Held-Out 20% Test Split Benchmark (n = 210)",
        font_size=19,
        bold=True,
        color=USTP_NAVY,
    )
    add_image_fit(
        slide,
        CHARTS_DIR / "model_comparison_f1.png",
        SAFE_LEFT + Inches(0.22),
        Inches(3.04),
        left_w - Inches(0.44),
        Inches(5.00),
    )

    # Crisp Navy+Gold Callout inside bottom of left card
    add_card(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(8.24),
        left_w - Inches(0.52),
        Inches(1.68),
        fill_color=USTP_NAVY,
        border_color=USTP_NAVY,
        left_accent=USTP_GOLD,
        accent_thickness=Inches(0.12),
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.54),
        Inches(8.38),
        left_w - Inches(0.96),
        Inches(0.36),
        text="HEADLINE RESULT",
        font_size=13.5,
        bold=True,
        color=USTP_GOLD,
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.54),
        Inches(8.76),
        left_w - Inches(0.96),
        Inches(1.04),
        text="ML more than doubles lexicon accuracy (71.9% vs. 23.3%\u201331.4%) and adds +0.20 Macro-F1 over every English lexicon.",
        font_size=17,
        bold=True,
        color=WHITE,
        line_spacing=1.20,
    )

    # Right Card (8.35" wide): Clean 6-row Table + short takeaway
    right_x = SAFE_LEFT + left_w + Inches(0.35)
    right_w = SAFE_W - left_w - Inches(0.35)  # 8.35"

    add_card(slide, right_x, Inches(2.30), right_w, Inches(7.90), top_accent=USTP_GOLD)
    add_textbox(
        slide,
        right_x + Inches(0.26),
        Inches(2.50),
        right_w - Inches(0.52),
        Inches(0.44),
        text="Exact Metrics (deliverables/ml_results.txt)",
        font_size=19,
        bold=True,
        color=USTP_NAVY,
    )
    comp_headers = ["Method", "Acc", "Macro-F1", "Wtd-F1"]
    comp_rows = [
        ["VADER (Lexicon)", "30.0%", "0.290", "0.316"],
        ["TextBlob (Lexicon)", "23.3%", "0.233", "0.181"],
        ["AFINN (Lexicon)", "31.4%", "0.320", "0.308"],
        ["Multinomial NB (TF-IDF)", "71.9%", "0.471", "0.665"],
        ["Logistic Regression (TF-IDF)", "64.8%", "0.524", "0.650"],
        ["Word+Char LogReg Ablation", "64.3%", "0.531", "0.646"],
    ]
    add_table(
        slide,
        right_x + Inches(0.24),
        Inches(3.06),
        right_w - Inches(0.48),
        Inches(4.92),
        comp_headers,
        comp_rows,
        [Inches(3.77), Inches(1.30), Inches(1.45), Inches(1.35)],
        font_size=15,
        header_font_size=15.5,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_row_idx=4,
    )
    add_bullets(
        slide,
        right_x + Inches(0.26),
        Inches(8.24),
        right_w - Inches(0.52),
        Inches(1.75),
        [
            ("Why ML Wins: ", "Learns Taglish & courtroom n-grams with retained negations (hindi, wala, di)."),
            ("Char Ablation: ", "char_wb(3,5) reaches 0.531 Macro-F1 on spelling variants."),
        ],
        font_size=15.5,
        space_after=10,
    )

    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 9/13]
Evaluating all six models head-to-head on the exact same 210-comment held-out test set reveals an unmistakable performance gap.
Standalone English lexicons struggle badly: TextBlob gets 23.3% accuracy and 0.233 Macro-F1, VADER 30.0% and 0.290, and AFINN 31.4% and 0.320.
Supervised TF-IDF models more than double accuracy and gain over 20 points in Macro-F1: Multinomial Naive Bayes hits 71.9% accuracy, balanced Logistic Regression achieves 0.524 Macro-F1, and adding character n-grams in our ablation pushes Macro-F1 further to 0.531 by handling informal Filipino spelling variants.""",
    )


def build_slide_10(slide):
    """Slide 10: Key Features & Platform Patterns."""
    configure_content_chrome(slide, "Key Features & Platform Patterns", 10)

    half_w = Inches(9.25)

    # Left Card (9.25" wide): top_tfidf_features.png + short callout
    add_card(slide, SAFE_LEFT, Inches(2.30), half_w, Inches(7.90), top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(2.50),
        half_w - Inches(0.52),
        Inches(0.44),
        text="Top Logistic Regression TF-IDF Features",
        font_size=19,
        bold=True,
        color=USTP_NAVY,
    )
    add_image_fit(
        slide,
        CHARTS_DIR / "top_tfidf_features.png",
        SAFE_LEFT + Inches(0.20),
        Inches(3.04),
        half_w - Inches(0.40),
        Inches(4.50),
    )
    add_card(
        slide,
        SAFE_LEFT + Inches(0.26),
        Inches(7.74),
        half_w - Inches(0.52),
        Inches(2.20),
        fill_color=SOFT_RED,
        border_color=NEG_RED,
        left_accent=NEG_RED,
        accent_thickness=Inches(0.12),
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.52),
        Inches(7.88),
        half_w - Inches(0.92),
        Inches(0.40),
        text="#1 Negative Token = 'hahaha' \u2014 Political Mockery!",
        font_size=17.5,
        bold=True,
        color=NEG_RED,
    )
    add_bullets(
        slide,
        SAFE_LEFT + Inches(0.52),
        Inches(8.34),
        half_w - Inches(0.92),
        Inches(1.48),
        [
            ("Negative Cues: ", "hahaha, walang, wala, puro, hindi, pera express cynicism."),
            ("Positive / Neutral: ", "atty, tama, god bless, kudos (Pos) vs. preside, senate, officer (Neu)."),
        ],
        font_size=15,
        space_after=8,
    )

    # Right Card (9.25" wide): platform_sentiment_comparison.png + short callout
    right_x = SAFE_LEFT + half_w + Inches(0.40)
    add_card(slide, right_x, Inches(2.30), half_w, Inches(7.90), top_accent=USTP_GOLD)
    add_textbox(
        slide,
        right_x + Inches(0.26),
        Inches(2.50),
        half_w - Inches(0.52),
        Inches(0.44),
        text="Cross-Platform Affective Distribution",
        font_size=19,
        bold=True,
        color=USTP_NAVY,
    )
    add_image_fit(
        slide,
        CHARTS_DIR / "platform_sentiment_comparison.png",
        right_x + Inches(0.20),
        Inches(3.04),
        half_w - Inches(0.40),
        Inches(4.50),
    )
    add_card(
        slide,
        right_x + Inches(0.26),
        Inches(7.74),
        half_w - Inches(0.52),
        Inches(2.20),
        fill_color=SOFT_NAVY,
        border_color=USTP_NAVY,
        left_accent=USTP_NAVY,
        accent_thickness=Inches(0.12),
    )
    add_textbox(
        slide,
        right_x + Inches(0.52),
        Inches(7.88),
        half_w - Inches(0.92),
        Inches(0.40),
        text="Full Corpus: 66.8% Neg | YouTube 67.6% vs. Reddit 55.9%",
        font_size=17,
        bold=True,
        color=USTP_NAVY,
    )
    add_bullets(
        slide,
        right_x + Inches(0.52),
        Inches(8.34),
        half_w - Inches(0.92),
        Inches(1.48),
        [
            ("Full Corpus (n = 11,969): ", "66.8% Neg (7,993), 20.4% Neu (2,436), 12.9% Pos (1,540)."),
            ("Platform Shift: ", "Reddit shows 35.2% Neutral (vs. 19.2% YT) from procedural legal debate."),
        ],
        font_size=15,
        space_after=8,
    )

    set_notes(
        slide,
        """[Presenter: Glenn Mark Anino | Slide 10/13]
Examining what our Logistic Regression model actually learned surfaces striking domain insights.
On the left, the single strongest Negative TF-IDF token is 'hahaha'—followed by 'walang', 'wala', 'puro', 'hindi', and 'pera'. In Philippine political comment sections, laughter signals cynical mockery rather than joy. Positive weights like 'atty', 'tama', 'god bless', and 'kudos' reflect praise for articulate legal arguments, while Neutral tokens capture Senate procedure.
On the right, across all 11,969 comments, full-corpus sentiment is 66.8% Negative, 20.4% Neutral, and 12.9% Positive. YouTube news audiences are more polarized at 67.6% Negative, whereas Reddit r/Philippines has a much higher Neutral share at 35.2% due to analytical legal discussion.""",
    )


def build_slide_11(slide):
    """Slide 11: Trends, Affective Cues & Challenges."""
    configure_content_chrome(slide, "Trends, Affective Cues & Challenges", 11)

    # Left Column (11.20" wide): Stacked temporal trend & affective cues charts
    left_w = Inches(11.20)

    add_card(slide, SAFE_LEFT, Inches(2.30), left_w, Inches(3.85), top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.24),
        Inches(2.44),
        left_w - Inches(0.48),
        Inches(0.36),
        text="Temporal Sentiment Trajectory (Nov 2025\u2013Nov 2026)",
        font_size=17,
        bold=True,
        color=USTP_NAVY,
    )
    add_image_fit(
        slide,
        CHARTS_DIR / "temporal_sentiment_trend.png",
        SAFE_LEFT + Inches(0.20),
        Inches(2.84),
        left_w - Inches(0.40),
        Inches(3.22),
    )

    add_card(slide, SAFE_LEFT, Inches(6.35), left_w, Inches(3.85), top_accent=POS_TEAL)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.24),
        Inches(6.49),
        left_w - Inches(0.48),
        Inches(0.36),
        text="Paralinguistic Affective Cues by Sentiment Class",
        font_size=17,
        bold=True,
        color=USTP_NAVY,
    )
    add_image_fit(
        slide,
        CHARTS_DIR / "affective_cues_by_sentiment.png",
        SAFE_LEFT + Inches(0.20),
        Inches(6.89),
        left_w - Inches(0.40),
        Inches(3.22),
    )

    # Right Column (7.35" wide): 4 Short Stacked Challenge Cards
    right_x = SAFE_LEFT + left_w + Inches(0.35)
    right_w = SAFE_W - left_w - Inches(0.35)  # 7.35"

    challenges = [
        (
            "1. 89.6% Multilingual Code-Switching",
            "Tagalog (71.8%), Taglish (11.7%), and Bisaya (6.1%) mix mid-clause, defeating English word lists.",
            USTP_NAVY,
        ),
        (
            "2. Mocking Laughter & Sarcasm",
            "Irony ('galing magpalusot haha') and \U0001f602 emojis flip literal polarity in rule-based lexicons.",
            NEG_RED,
        ),
        (
            "3. Informal Spelling Variants",
            "SMS contractions ('wlang', 'nlng', 'cya') split word unigrams\u2014partially eased by char n-grams.",
            USTP_GOLD,
        ),
        (
            "4. Single-Thread Reddit Window",
            "Reddit reflects one Jul 6\u20137 hearing vs. multi-month YouTube; 70.4% Neg skew tightens minority bounds.",
            POS_TEAL,
        ),
    ]
    ch_h = Inches(1.82)
    ch_gap = Inches(0.20)
    for idx, (ctitle, cbody, ccol) in enumerate(challenges):
        cy = Inches(2.30) + idx * (ch_h + ch_gap)
        add_card(slide, right_x, cy, right_w, ch_h, fill_color=WHITE, border_color=BORDER, left_accent=ccol, accent_thickness=Inches(0.12))
        add_textbox(
            slide,
            right_x + Inches(0.28),
            cy + Inches(0.16),
            right_w - Inches(0.48),
            Inches(0.40),
            text=ctitle,
            font_size=17,
            bold=True,
            color=USTP_NAVY,
        )
        add_textbox(
            slide,
            right_x + Inches(0.28),
            cy + Inches(0.62),
            right_w - Inches(0.48),
            Inches(1.06),
            text=cbody,
            font_size=15,
            color=TEXT_DARK,
            line_spacing=1.18,
        )

    set_notes(
        slide,
        """[Presenter: Glenn Mark Anino | Slide 11/13]
On the left, temporal trends show Negative sentiment remaining persistently dominant across trial spikes from November 2025 through November 2026, while paralinguistic cues—exclamation marks, ALL-CAPS ratio, and emoji counts—vary systematically across sentiment classes.
On the right, four key domain challenges emerge: first, 89.6% non-pure-English code-switching; second, political sarcasm and mocking laughter emojis; third, informal Philippine SMS spellings like 'wlang' and 'nlng' that fragment word vocabularies; and fourth, Reddit's single-megathread July window combined with 70.4% Negative class skew.""",
    )


def build_slide_12(slide):
    """Slide 12: Conclusion & Affective Computing."""
    configure_content_chrome(slide, "Conclusion & Affective Computing", 12)

    # Full-width clean subtitle line (no clipped dark pill)
    add_textbox(
        slide,
        SAFE_LEFT,
        Inches(2.24),
        SAFE_W,
        Inches(0.42),
        text="Connecting Empirical Findings Directly to Rosalind Picard's Affective Computing (1997)",
        font_size=18,
        bold=True,
        color=TEXT_SLATE,
    )

    # 3 Spacious Vertical Navy+Gold Pillar Cards
    pillars = [
        (
            "PILLAR 01",
            "Cultural Relativity of Affect",
            [
                "Picard (1997) stresses emotion expression is culturally grounded.",
                "89.6% of PH civic affect flows in Tagalog, Taglish, and Bisaya.",
                "English lexicons mislabel 51%\u201382% of Tagalog outrage as Neutral.",
            ],
        ),
        (
            "PILLAR 02",
            "Paralinguistic Text Cues",
            [
                "ALL-CAPS, '!', and emojis act as digital prosody signaling arousal.",
                "Dual-text preprocessing preserves cues while normalizing ML tokens.",
                "Mocking \U0001f602 and 'hahaha' prove arousal cues need pragmatic context.",
            ],
        ),
        (
            "PILLAR 03",
            "Human-in-the-Loop Affective AI",
            [
                "Native 5-rater annotation (\u03ba = 0.8409) anchors supervised models.",
                "Retained negations (not, hindi, wala, dili) preserve civic stance.",
                "Next step: Multilingual transformers (XLM-R / Tagalog RoBERTa).",
            ],
        ),
    ]

    p_gap = Inches(0.36)
    p_w = (SAFE_W - 2 * p_gap) / 3  # 6.06"
    p_y = Inches(2.80)
    p_h = Inches(5.52)
    band_h = Inches(1.24)

    for idx, (tag, heading, bullets) in enumerate(pillars):
        px = SAFE_LEFT + idx * (p_w + p_gap)
        add_card(slide, px, p_y, p_w, p_h, fill_color=WHITE, border_color=BORDER)
        # Top Navy header band + Gold accent strip
        add_rect(slide, px, p_y, p_w, band_h, fill_color=USTP_NAVY)
        add_rect(slide, px, p_y + band_h, p_w, Inches(0.08), fill_color=USTP_GOLD)
        add_textbox(
            slide,
            px + Inches(0.28),
            p_y + Inches(0.16),
            p_w - Inches(0.56),
            Inches(0.34),
            text=tag,
            font_size=13.5,
            bold=True,
            color=USTP_GOLD,
        )
        add_textbox(
            slide,
            px + Inches(0.28),
            p_y + Inches(0.52),
            p_w - Inches(0.56),
            Inches(0.60),
            text=heading,
            font_size=21,
            bold=True,
            color=WHITE,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_bullets(
            slide,
            px + Inches(0.28),
            p_y + band_h + Inches(0.30),
            p_w - Inches(0.56),
            p_h - band_h - Inches(0.45),
            bullets,
            font_size=17,
            space_after=18,
        )

    # Bottom Concise Navy+Gold Summary Bar
    bar_y = Inches(8.56)
    bar_h = Inches(1.64)
    add_card(
        slide,
        SAFE_LEFT,
        bar_y,
        SAFE_W,
        bar_h,
        fill_color=USTP_NAVY,
        border_color=USTP_NAVY,
        left_accent=USTP_GOLD,
        accent_thickness=Inches(0.14),
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.36),
        bar_y + Inches(0.16),
        Inches(4.00),
        Inches(0.34),
        text="EMPIRICAL CONCLUSION",
        font_size=13.5,
        bold=True,
        color=USTP_GOLD,
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.36),
        bar_y + Inches(0.54),
        SAFE_W - Inches(0.66),
        Inches(0.96),
        text=(
            "Supervised TF-IDF ML (71.9% MNB Acc; 0.524 LogReg Macro-F1) more than doubles English lexicons "
            "(23.3%\u201331.4%), proving Philippine Affective AI requires multilingual, culturally grounded modeling."
        ),
        font_size=19,
        bold=True,
        color=WHITE,
        line_spacing=1.20,
    )

    set_notes(
        slide,
        """[Presenter: Glenn Mark Anino | Slide 12/13]
To conclude, our study ties directly back to Rosalind Picard's foundational 1997 framework in Affective Computing across three pillars.
First, Cultural Relativity of Affect: 89.6% of Philippine civic emotion flows through Tagalog, Taglish, and Bisaya, causing off-the-shelf English lexicons to miss 51% to 82% of Tagalog emotion as Neutral.
Second, Paralinguistic Text Cues: capitalization, exclamation marks, and emojis act as digital prosody, but mocking emojis and 'hahaha' prove they require pragmatic context rather than static positive weights.
Third, Human-in-the-Loop Affective AI: native 5-rater gold annotation (Fleiss' kappa 0.8409) and retained negations enable supervised TF-IDF models to more than double lexicon performance—and point toward multilingual transformers like XLM-R as future work.""",
    )


def build_slide_13(slide):
    """Slide 13: References."""
    configure_content_chrome(slide, "References", 13)

    # Top Card: Clean APA 7th References
    add_card(slide, SAFE_LEFT, Inches(2.35), SAFE_W, Inches(5.55), top_accent=USTP_NAVY)
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.32),
        Inches(2.58),
        SAFE_W - Inches(0.64),
        Inches(0.46),
        text="Academic & Technical References (APA 7th Edition)",
        font_size=20,
        bold=True,
        color=USTP_NAVY,
    )
    refs = [
        "Hutto, C. J., & Gilbert, E. (2014). VADER: A parsimonious rule-based model for sentiment analysis of social media text. Proceedings of ICWSM, 8(1), 216\u2013225.",
        "Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. Biometrics, 33(1), 159\u2013174.",
        "Loria, S. (2018). TextBlob: Simplified text processing (Version 0.15.3) [Computer software]. https://textblob.readthedocs.io/",
        "Nielsen, F. \u00c5. (2011). A new ANEW: Evaluation of a word list for sentiment analysis in microblogs. Proceedings of the ESWC2011 Workshop on Making Sense of Microposts, 93\u201398.",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, \u00c9. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825\u20132830.",
        "Picard, R. W. (1997). Affective Computing. MIT Press.",
    ]
    add_bullets(
        slide,
        SAFE_LEFT + Inches(0.32),
        Inches(3.16),
        SAFE_W - Inches(0.64),
        Inches(4.55),
        refs,
        font_size=15.5,
        space_after=13,
        line_spacing=1.18,
        bullet_char="",
    )

    # Bottom GitHub Repository & Reproducibility Box
    repo_y = Inches(8.18)
    repo_h = Inches(2.02)
    add_card(
        slide,
        SAFE_LEFT,
        repo_y,
        SAFE_W,
        repo_h,
        fill_color=USTP_NAVY,
        border_color=USTP_NAVY,
        left_accent=USTP_GOLD,
        accent_thickness=Inches(0.14),
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.36),
        repo_y + Inches(0.22),
        SAFE_W - Inches(0.72),
        Inches(0.42),
        text="PROJECT REPOSITORY & REPRODUCIBILITY",
        font_size=15,
        bold=True,
        color=USTP_GOLD,
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.36),
        repo_y + Inches(0.74),
        SAFE_W - Inches(0.72),
        Inches(0.48),
        text="GitHub:  https://github.com/6reenhorn/sara-impeachment-affective-pit",
        font_size=18.5,
        bold=True,
        color=WHITE,
    )
    add_textbox(
        slide,
        SAFE_LEFT + Inches(0.36),
        repo_y + Inches(1.30),
        SAFE_W - Inches(0.72),
        Inches(0.48),
        text="Verify & Reproduce:  python run_pipeline.py --mode gold   |   pytest -v tests/verify_deliverables.py  (6/6 checks pass)",
        font_size=15.5,
        color=LIGHT_SLATE,
    )

    set_notes(
        slide,
        """[Presenter: Glenn Mark Anino | Slide 13/13]
Here are our APA 7th edition references covering VADER (Hutto & Gilbert, 2014), Landis and Koch (1977), TextBlob (Loria, 2018), AFINN (Nielsen, 2011), scikit-learn (Pedregosa et al., 2011), and Picard (1997) for Affective Computing.
All code, anonymized datasets, 5-member gold annotations, charts, and automated pytest checks are publicly reproducible in our GitHub repository. Thank you for listening—we are now open for questions.""",
    )


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------
def build_presentation():
    """Load USTP template, clone content chrome cleanly to 13 slides, populate, and save."""
    if not TEMPLATE_PPTX.exists():
        raise FileNotFoundError(f"USTP template not found: {TEMPLATE_PPTX}")

    prs = Presentation(str(TEMPLATE_PPTX))
    if len(prs.slides) != 2:
        raise RuntimeError(f"Expected 2 template slides in {TEMPLATE_PPTX}, found {len(prs.slides)}")

    # Clone Template Slide 2 (index 1) 11 times BEFORE populating content so all Slides 2..13 share pure USTP chrome
    template_content_slide = prs.slides[1]
    for _ in range(11):
        clone_template_slide(prs, template_content_slide)

    if len(prs.slides) != 13:
        raise RuntimeError(f"Expected 13 slides after cloning, got {len(prs.slides)}")

    builders = [
        build_slide_01,
        build_slide_02,
        build_slide_03,
        build_slide_04,
        build_slide_05,
        build_slide_06,
        build_slide_07,
        build_slide_08,
        build_slide_09,
        build_slide_10,
        build_slide_11,
        build_slide_12,
        build_slide_13,
    ]
    for slide, builder_fn in zip(prs.slides, builders):
        builder_fn(slide)

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    print(f"Saved {len(prs.slides)}-slide USTP presentation ({prs.slide_width/914400:.3f}\" x {prs.slide_height/914400:.3f}\") to {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_presentation()
