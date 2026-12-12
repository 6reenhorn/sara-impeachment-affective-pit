"""Build the CS412 Week 14 PIT 13-slide PowerPoint presentation.

Generates ``deliverables/CS412_PIT_Presentation.pptx`` (16:9 widescreen,
13.333" x 7.5") with a Clean Academic Light theme, aspect-ratio-preserving
chart embedding via PIL.Image, and detailed presenter speaker notes on all
13 slides.
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parents[2]
DELIVERABLES_DIR = ROOT_DIR / "deliverables"
CHARTS_DIR = DELIVERABLES_DIR / "charts"
OUTPUT_PPTX = DELIVERABLES_DIR / "CS412_PIT_Presentation.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MARGIN = Inches(0.5)
CONTENT_W = SLIDE_W - 2 * MARGIN  # 12.333"
TOTAL_SLIDES = 13

FONT_FAMILY = "Calibri"

# Clean Academic Light Palette
NAVY = RGBColor(0x1D, 0x35, 0x57)        # #1D3557
NAVY_DARK = RGBColor(0x14, 0x25, 0x3D)   # #14253D
CANVAS = RGBColor(0xF8, 0xFA, 0xFC)      # #F8FAFC
WHITE = RGBColor(0xFF, 0xFF, 0xFF)       # #FFFFFF
ALT_ROW = RGBColor(0xF1, 0xF5, 0xF9)     # #F1F5F9
SOFT_BLUE = RGBColor(0xEF, 0xF6, 0xFF)   # #EFF6FF
SOFT_RED = RGBColor(0xFD, 0xF2, 0xF2)    # #FDF2F2
SOFT_TEAL = RGBColor(0xEC, 0xFD, 0xF5)   # #ECFDF5
TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)   # #1E293B
TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)  # #64748B
BORDER = RGBColor(0xCB, 0xD5, 0xE1)      # #CBD5E1
DIVIDER = RGBColor(0xE2, 0xE8, 0xF0)     # #E2E8F0

# Matching Sentiment / Chart Palette
NEG_RED = RGBColor(0xD6, 0x45, 0x50)     # #D64550
NEU_GRAY = RGBColor(0x8D, 0x99, 0xAE)    # #8D99AE
POS_TEAL = RGBColor(0x2A, 0x9D, 0x8F)    # #2A9D8F
LIGHT_SLATE = RGBColor(0xCB, 0xD5, 0xE1)


# ---------------------------------------------------------------------------
# Layout & Typography Helpers
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color):
    """Set solid background color on a slide."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color=None, border_color=None, border_pt=1.0, rounded=False):
    """Add a rectangle or rounded rectangle shape."""
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    if rounded:
        shape.adjustments[0] = 0.04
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


def add_card(slide, left, top, width, height, fill_color=WHITE, border_color=BORDER, accent_color=None):
    """Draw a clean card with subtle border and optional top accent bar."""
    card = add_rect(slide, left, top, width, height, fill_color=fill_color, border_color=border_color, border_pt=0.9)
    if accent_color is not None:
        add_rect(slide, left, top, width, Inches(0.06), fill_color=accent_color, border_color=None)
    return card


def add_textbox(
    slide,
    left,
    top,
    width,
    height,
    text="",
    font_size=12,
    bold=False,
    italic=False,
    color=TEXT_DARK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    line_spacing=1.15,
):
    """Add a single-style textbox with zero internal padding surprises."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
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
    font_size=12,
    color=TEXT_DARK,
    space_after=6,
    line_spacing=1.15,
    bullet_char="\u2022 ",
):
    """Add formatted bullet paragraphs where each item can be str or (bold_prefix, rest)."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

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
            r1.font.color.rgb = NAVY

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


def add_header(slide, kicker, title):
    """Render consistent top accent stripe, section kicker, slide title, and divider."""
    set_slide_bg(slide, CANVAS)
    # Top navy accent bar
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.08), fill_color=NAVY)
    # Kicker
    add_textbox(
        slide,
        MARGIN,
        Inches(0.18),
        CONTENT_W,
        Inches(0.24),
        text=kicker.upper(),
        font_size=10,
        bold=True,
        color=POS_TEAL,
    )
    # Main slide title
    add_textbox(
        slide,
        MARGIN,
        Inches(0.40),
        CONTENT_W,
        Inches(0.46),
        text=title,
        font_size=22,
        bold=True,
        color=NAVY,
    )
    # Subtle rule
    add_rect(slide, MARGIN, Inches(0.92), CONTENT_W, Inches(0.02), fill_color=DIVIDER)


def add_footer(slide, slide_num, dark=False):
    """Render subtle footer caption and slide number (1 / 13 .. 13 / 13)."""
    text_color = LIGHT_SLATE if dark else TEXT_MUTED
    if not dark:
        add_rect(slide, MARGIN, Inches(7.04), CONTENT_W, Inches(0.015), fill_color=DIVIDER)
    add_textbox(
        slide,
        MARGIN,
        Inches(7.08),
        Inches(9.5),
        Inches(0.28),
        text="CS412 Affective Computing | Public Sentiment & Affective Analysis of VP Sara Duterte's Impeachment Trial",
        font_size=9.5,
        color=text_color,
    )
    add_textbox(
        slide,
        SLIDE_W - MARGIN - Inches(1.4),
        Inches(7.08),
        Inches(1.4),
        Inches(0.28),
        text=f"{slide_num} / {TOTAL_SLIDES}",
        font_size=10,
        bold=True,
        color=WHITE if dark else NAVY,
        align=PP_ALIGN.RIGHT,
    )


def add_image_fit(slide, img_path, box_left, box_top, box_width, box_height):
    """Embed a PNG inside a target box preserving exact pixel aspect ratio via PIL.Image."""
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
    font_size=10,
    header_font_size=10.5,
    col_aligns=None,
    highlight_row_idx=None,
):
    """Add a styled academic table with navy header and alternating light rows."""
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    table = table_shape.table

    for c_idx, w in enumerate(col_widths):
        table.columns[c_idx].width = w

    def _format_cell(cell, text, fsize, bold, fg, bg, align):
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = align
        run = p.add_run()
        run.text = str(text)
        run.font.name = FONT_FAMILY
        run.font.size = Pt(fsize)
        run.font.bold = bold
        run.font.color.rgb = fg

    for c_idx, h_text in enumerate(headers):
        align = col_aligns[c_idx] if col_aligns else PP_ALIGN.LEFT
        _format_cell(table.cell(0, c_idx), h_text, header_font_size, True, WHITE, NAVY, align)

    for r_idx, row in enumerate(rows):
        is_hl = highlight_row_idx is not None and r_idx == highlight_row_idx
        bg = SOFT_TEAL if is_hl else (ALT_ROW if r_idx % 2 == 1 else WHITE)
        for c_idx, val in enumerate(row):
            align = col_aligns[c_idx] if col_aligns else PP_ALIGN.LEFT
            _format_cell(
                table.cell(r_idx + 1, c_idx),
                val,
                font_size,
                is_hl or (c_idx == 0 and len(rows) <= 6),
                NAVY if is_hl else TEXT_DARK,
                bg,
                align,
            )
    return table_shape


def set_notes(slide, notes_text):
    """Attach presenter speaker notes to a slide."""
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = notes_text.strip()


# ---------------------------------------------------------------------------
# Slide Builders (Slides 1 to 13)
# ---------------------------------------------------------------------------
def build_slide_01(prs):
    """Slide 1: Title Page (Navy hero slide)."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)

    # Top tri-color affective accent strip (Negative / Neutral / Positive)
    seg_w = SLIDE_W / 3
    add_rect(slide, Inches(0), Inches(0), seg_w, Inches(0.10), fill_color=NEG_RED)
    add_rect(slide, seg_w, Inches(0), seg_w, Inches(0.10), fill_color=NEU_GRAY)
    add_rect(slide, seg_w * 2, Inches(0), seg_w, Inches(0.10), fill_color=POS_TEAL)

    # University / Course Tag
    add_rect(slide, Inches(0.8), Inches(0.95), Inches(8.6), Inches(0.42), fill_color=NAVY_DARK, border_color=POS_TEAL, border_pt=1.0)
    add_textbox(
        slide,
        Inches(0.95),
        Inches(1.00),
        Inches(8.3),
        Inches(0.32),
        text="USTP  |  CS412 — CS Elective 2 (Affective Computing)  |  1st Sem, SY 2026–2027",
        font_size=12.5,
        bold=True,
        color=POS_TEAL,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # Hero Title
    add_textbox(
        slide,
        Inches(0.8),
        Inches(1.65),
        Inches(11.7),
        Inches(1.75),
        text="Public Sentiment & Affective Analysis of VP Sara Duterte's Impeachment Trial (YouTube & Reddit)",
        font_size=34,
        bold=True,
        color=WHITE,
        line_spacing=1.18,
    )

    # Subtitle
    add_textbox(
        slide,
        Inches(0.8),
        Inches(3.45),
        Inches(11.4),
        Inches(0.55),
        text="Benchmarking English Sentiment Lexicons (VADER, TextBlob, AFINN) Against Supervised TF-IDF Machine Learning on a 5-Member Human Gold Standard",
        font_size=15,
        italic=True,
        color=LIGHT_SLATE,
    )

    # Metadata Card
    add_rect(slide, Inches(0.8), Inches(4.30), Inches(11.73), Inches(2.25), fill_color=NAVY_DARK, border_color=RGBColor(0x3B, 0x59, 0x84), border_pt=1.0)
    add_rect(slide, Inches(0.8), Inches(4.30), Inches(0.08), Inches(2.25), fill_color=POS_TEAL)

    meta_rows = [
        ("Instructor:", "Love Jhoye M. Raboy, PhD"),
        ("Course & Section:", "[BSCS — Section]"),
        ("Date:", "December 2026"),
        ("Group Members:", "John Cyril Espina, Den Jester Antonio, Sophia Marie Flores, John Jaybird Casia, Glenn Mark Anino"),
    ]
    y = Inches(4.48)
    for label, val in meta_rows:
        add_textbox(slide, Inches(1.10), y, Inches(2.15), Inches(0.38), text=label, font_size=13, bold=True, color=POS_TEAL)
        add_textbox(slide, Inches(3.25), y, Inches(9.0), Inches(0.45), text=val, font_size=13, color=WHITE)
        y += Inches(0.46)

    add_footer(slide, 1, dark=True)
    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 1/13]
Good day Dr. Raboy and classmates. We are presenting our CS412 Week 14 PIT on Public Sentiment and Affective Analysis of Vice President Sara Duterte's 2026 Senate Impeachment Trial across YouTube and Reddit.
Our group—John Cyril Espina, Den Jester Antonio, Sophia Marie Flores, John Jaybird Casia, and Glenn Mark Anino—collected and analyzed nearly 12,000 real Filipino social media comments to test how well off-the-shelf English sentiment lexicons perform compared to supervised machine learning grounded on a 5-member human gold standard.""",
    )


def build_slide_02(prs):
    """Slide 2: Introduction."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "1. Introduction", "Philippine Civic Discourse Meets Affective Computing")

    # Left Card: Domain Context
    add_card(slide, MARGIN, Inches(1.15), Inches(5.95), Inches(3.25), accent_color=NAVY)
    add_textbox(slide, Inches(0.70), Inches(1.30), Inches(5.55), Inches(0.35), text="Domain Context: 2026 Senate Impeachment Trial", font_size=15, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(0.70),
        Inches(1.72),
        Inches(5.55),
        Inches(2.55),
        [
            ("High-Stakes Civic Event: ", "The 2026 impeachment trial of VP Sara Duterte generated intense national debate across broadcast news and online forums."),
            ("Dual-Platform Ecosystem: ", "YouTube comment sections across 10 Philippine news outlets capture broad public outrage and praise, while Reddit r/Philippines hosts analytical trial discussions."),
            ("Multilingual Reality: ", "89.6% of clean comments are non-pure-English (71.8% Tagalog, 11.7% Taglish, 6.1% Bisaya/Other)."),
        ],
        font_size=12,
        space_after=8,
    )

    # Right Card: Why Civic Sentiment Matters
    add_card(slide, Inches(6.65), Inches(1.15), Inches(6.18), Inches(3.25), accent_color=POS_TEAL)
    add_textbox(slide, Inches(6.85), Inches(1.30), Inches(5.78), Inches(0.35), text="Why Civic Sentiment Matters for Affective Computing", font_size=15, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(6.85),
        Inches(1.72),
        Inches(5.78),
        Inches(2.55),
        [
            ("Measuring Public Affect: ", "Tracking civic emotion—anger, distrust, hope, and institutional support—reveals how citizens react to live constitutional proceedings."),
            ("Paralinguistic Cues: ", "Social media users express emotional arousal via ALL-CAPS, exclamation marks, and emojis (e.g., sarcastic 😂 vs. supportive ❤)."),
            ("Cultural Blind Spot Risk: ", "Applying Western English affective tools directly to Filipino discourse risks silencing genuine citizen sentiment as 'Neutral'."),
        ],
        font_size=12,
        space_after=8,
    )

    # Bottom Hero Card: Core Research Question & Pipeline Summary
    add_card(slide, MARGIN, Inches(4.60), CONTENT_W, Inches(2.22), fill_color=SOFT_BLUE, border_color=NAVY, accent_color=NEG_RED)
    add_textbox(slide, Inches(0.70), Inches(4.76), Inches(11.9), Inches(0.32), text="CORE RESEARCH QUESTION", font_size=11.5, bold=True, color=NEG_RED)
    add_textbox(
        slide,
        Inches(0.70),
        Inches(5.08),
        Inches(11.9),
        Inches(0.82),
        text="How accurately do rule-based English sentiment lexicons (VADER, TextBlob, AFINN) classify multilingual Filipino political comments compared to supervised TF-IDF machine learning (Logistic Regression & Multinomial Naive Bayes) trained on a 5-member Human Gold Standard?",
        font_size=14.5,
        bold=True,
        color=NAVY,
        line_spacing=1.2,
    )
    add_textbox(
        slide,
        Inches(0.70),
        Inches(6.08),
        Inches(11.9),
        Inches(0.58),
        text="End-to-End 5-Stage Pipeline:  [1] Ethical Mining (14,110 raw)  \u2192  [2] Bilingual NLP Preprocessing (11,969 clean)  \u2192  [3] Lexicon Benchmarking  \u2192  [4] 5-Member Gold Annotation (1,050 rows, \u03ba=0.841) & TF-IDF ML  \u2192  [5] Comparative Affective Analysis",
        font_size=11.5,
        bold=True,
        color=TEXT_DARK,
    )

    add_footer(slide, 2)
    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 2/13]
To set the context, the 2026 Senate Impeachment Trial of VP Sara Duterte is one of the most polarizing constitutional events in the Philippines, sparking massive public emotion across broadcast news channels on YouTube and civic megathreads on Reddit's r/Philippines.
From an Affective Computing standpoint, understanding civic emotion—whether anger, distrust, hope, or support—requires tools that actually understand how Filipinos express emotion online. Nearly 90% of our corpus is Tagalog, Taglish, or Bisaya rather than pure English.
This leads directly to our core research question: how do popular English sentiment lexicons like VADER, TextBlob, and AFINN perform on multilingual Philippine political discourse compared to supervised TF-IDF machine learning trained on a rigorous 5-member human gold standard?""",
    )


def build_slide_03(prs):
    """Slide 3: Dataset & Collection Process."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "2. Dataset & Collection Process", "11,969 Clean Comments Across 10 PH News Outlets & Reddit")

    # 4 KPI Cards
    kpis = [
        ("14,110 \u2192 11,969", "Raw \u2192 Clean Comments", "11,102 YouTube + 867 Reddit", NAVY),
        ("33 YT / 10 Outlets", "Plus r/Philippines", "34 total public sources", POS_TEAL),
        ("8,767", "Unique Hashed Users", "8,405 YT + 362 Reddit", NAVY),
        ("12.0\u00d7", "Above 1,000 Minimum", "11,969 / 1,000 target", NEG_RED),
    ]
    card_w = Inches(2.91)
    gap = Inches(0.23)
    for idx, (val, label, sub, col) in enumerate(kpis):
        x = MARGIN + idx * (card_w + gap)
        add_card(slide, x, Inches(1.10), card_w, Inches(1.30), accent_color=col)
        add_textbox(slide, x + Inches(0.12), Inches(1.22), card_w - Inches(0.24), Inches(0.45), text=val, font_size=20, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(slide, x + Inches(0.12), Inches(1.68), card_w - Inches(0.24), Inches(0.28), text=label, font_size=11.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_textbox(slide, x + Inches(0.12), Inches(1.98), card_w - Inches(0.24), Inches(0.26), text=sub, font_size=10, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # Left: Source Breakdown Table
    add_card(slide, MARGIN, Inches(2.55), Inches(6.95), Inches(4.32), accent_color=NAVY)
    add_textbox(slide, Inches(0.68), Inches(2.67), Inches(6.6), Inches(0.30), text="Clean Dataset Breakdown by Source (src/01_mining/sources.csv & Reddit 1uophc7)", font_size=12, bold=True, color=NAVY)
    src_headers = ["Source / Outlet", "Platform", "Clean Comments", "Share"]
    src_rows = [
        ["ABS-CBN News", "YouTube", "2,993", "25.0%"],
        ["UNTV News and Rescue", "YouTube", "2,819", "23.6%"],
        ["TV5 News Philippines", "YouTube", "2,510", "21.0%"],
        ["GMA News", "YouTube", "1,720", "14.4%"],
        ["r/Philippines (Megathread 1uophc7)", "Reddit", "867", "7.2%"],
        ["NET25 News and Information", "YouTube", "570", "4.8%"],
        ["Rappler", "YouTube", "208", "1.7%"],
        ["Bilyonaryo News Channel", "YouTube", "149", "1.2%"],
        ["Philstar / INQUIRER / ANC 24/7 (3 outlets)", "YouTube", "133", "1.1%"],
        ["TOTAL (33 YT videos + 1 Reddit thread)", "Combined", "11,969", "100.0%"],
    ]
    add_table(
        slide,
        Inches(0.68),
        Inches(3.02),
        Inches(6.59),
        Inches(3.72),
        src_headers,
        src_rows,
        [Inches(3.25), Inches(1.05), Inches(1.32), Inches(0.97)],
        font_size=9.5,
        header_font_size=10,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_row_idx=9,
    )

    # Right: Ethical Data Collection Protocol Checklist
    add_card(slide, Inches(7.65), Inches(2.55), Inches(5.18), Inches(4.32), fill_color=SOFT_BLUE, accent_color=POS_TEAL)
    add_textbox(slide, Inches(7.85), Inches(2.67), Inches(4.80), Inches(0.32), text="Ethical Data Collection & Privacy Protocol", font_size=13.5, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(7.85),
        Inches(3.08),
        Inches(4.80),
        Inches(3.65),
        [
            ("Public Data Only: ", "Collected strictly from public Philippine broadcast YouTube channels and public r/Philippines megathread (1uophc7, Jul 6–7, 2026); zero automated interaction."),
            ("SHA-256 User Hashing: ", "Author usernames/IDs are one-way SHA-256 hashed for anti-spam capping (\u22645 comments/user) and never stored in raw deliverables."),
            ("Inline PII Scrubbing: ", "All @handle and u/handle mentions plus HTML entities are scrubbed from comment bodies."),
            ("Gitignored Raw Snapshots: ", "data/raw/reddit_json/ is gitignored to avoid redistributing raw Reddit metadata."),
            ("Minimal Schema Deliverable: ", "deliverables/raw_comments.csv stores only 4 allowed columns: platform, timestamp_utc, likes, text."),
        ],
        font_size=11,
        space_after=8,
        bullet_char="\u2713 ",
    )

    add_footer(slide, 3)
    set_notes(
        slide,
        """[Presenter: Den Jester Antonio | Slide 3/13]
Here is our dataset and ethical collection process. Starting from 14,110 raw comments, we retained 11,969 clean unique comments from 8,767 unique hashed users—exceeding the 1,000-comment minimum requirement by 12 times.
Our YouTube corpus spans 33 trial clips and coverages across 10 major Philippine news outlets listed in src/01_mining/sources.csv, led by ABS-CBN News, UNTV, TV5, and GMA News. We paired this with 867 clean comments from the public r/Philippines impeachment megathread (thread ID 1uophc7).
Ethically, we collected only public data with zero user interaction, hashed all author IDs via one-way SHA-256, scrubbed inline @handle and u/handle mentions, gitignored raw reddit_json snapshots, and restricted deliverables/raw_comments.csv to strictly four columns: platform, timestamp_utc, likes, and text.""",
    )


def build_slide_04(prs):
    """Slide 4: Preprocessing Techniques."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "3. Preprocessing Techniques", "Cleaning Funnel, Dual-Text Representation & Negation Preservation")

    # Top Left: Cleaning Funnel Table
    add_card(slide, MARGIN, Inches(1.10), Inches(6.55), Inches(3.22), accent_color=NAVY)
    add_textbox(slide, Inches(0.68), Inches(1.22), Inches(6.20), Inches(0.30), text="Unified NLP Cleaning Funnel (deliverables/preprocessing_summary.txt)", font_size=12.5, bold=True, color=NAVY)
    funnel_headers = ["Processing Stage", "Total", "YouTube", "Reddit"]
    funnel_rows = [
        ["0. Raw merged & PII-scrubbed input", "14,110", "12,779", "1,331"],
        ["1. Clean HTML/URLs/handles & drop empty", "13,888", "12,560", "1,328"],
        ["2. Exact normalized-text deduplication", "13,573", "12,245", "1,328"],
        ["3. Keep comments with \u2265 3 words", "12,903", "11,641", "1,262"],
        ["4. Cap \u2264 5 comments per unique user_hash", "11,969", "11,102", "867"],
        ["5. Final NLP-preprocessed dataset", "11,969", "11,102", "867"],
    ]
    add_table(
        slide,
        Inches(0.68),
        Inches(1.58),
        Inches(6.20),
        Inches(2.58),
        funnel_headers,
        funnel_rows,
        [Inches(3.50), Inches(0.90), Inches(0.95), Inches(0.85)],
        font_size=10,
        header_font_size=10.5,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_row_idx=5,
    )

    # Top Right: Dual-Text Design & NLP Techniques
    add_card(slide, Inches(7.25), Inches(1.10), Inches(5.58), Inches(3.22), accent_color=POS_TEAL)
    add_textbox(slide, Inches(7.45), Inches(1.22), Inches(5.20), Inches(0.30), text="Dual-Text Design & Bilingual NLP Normalization", font_size=12.5, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(7.45),
        Inches(1.58),
        Inches(5.20),
        Inches(2.60),
        [
            ("Dual-Text Architecture: ", "text_clean retains ALL-CAPS, '!', and emojis for VADER arousal scoring; text_lemmatized feeds TF-IDF bag-of-words ML."),
            ("Bilingual Stopwords (EN + FIL): ", "Removes high-frequency noise (ang, ng, sa, the, of) while preserving negations: not, hindi, di, wala, dili, huwag."),
            ("POS-Aware Lemmatization: ", "NLTK WordNet lemmatizer normalizes English inflections (e.g., wasting \u2192 waste, courts \u2192 court, bludgeoning \u2192 bludgeon)."),
            ("Corpus Stats: ", "Median 12.0 words/comment; Mean 17.5 words/comment."),
        ],
        font_size=11,
        space_after=7,
    )

    # Bottom: 3 Real Before/After Examples
    add_card(slide, MARGIN, Inches(4.48), CONTENT_W, Inches(2.42), fill_color=ALT_ROW, accent_color=NEG_RED)
    add_textbox(slide, Inches(0.68), Inches(4.60), Inches(11.9), Inches(0.28), text="Real Before / After NLP Transformation Examples (from deliverables/preprocessing_summary.txt)", font_size=12, bold=True, color=NAVY)

    ex_headers = ["Platform & Language", "text_clean (Preserved for VADER / Lexicons)", "text_lemmatized (Normalized for TF-IDF ML)"]
    ex_rows = [
        [
            "YouTube | Filipino/Tagalog",
            "Luistro umuwi ka nlng sa batangas sayang lang talaga bayad saiyo ng taumbayan",
            "luistro umuwi nlng batangas sayang bayad saiyo taumbayan",
        ],
        [
            "YouTube | English",
            "MAM CAN YOU PLEASE SPELL BLUDGEONING?!? \U0001f602\U0001f602\U0001f602...",
            "mam please spell bludgeon",
        ],
        [
            "YouTube | Taglish",
            "WASTING OF THE COURTS TIME, COUNCIL FOR THE DEFENSE. KAKA UMAY KAYO. WALA KAYONG DEFENSA. NAG THREAT ANG VP!!!",
            "waste court time council defense kaka umay wala kayong defensa threat vp",
        ],
    ]
    add_table(
        slide,
        Inches(0.68),
        Inches(4.92),
        Inches(11.97),
        Inches(1.86),
        ex_headers,
        ex_rows,
        [Inches(2.30), Inches(5.17), Inches(4.50)],
        font_size=9.5,
        header_font_size=10,
    )

    add_footer(slide, 4)
    set_notes(
        slide,
        """[Presenter: Sophia Marie Flores | Slide 4/13]
In Stage 2, our unified NLP pipeline reduced 14,110 raw comments down to 11,969 clean comments through five auditable filters: HTML/URL/handle scrubbing, exact deduplication, a minimum 3-word length filter, and an anti-spam cap of at most 5 comments per hashed user.
Crucially, we implemented a dual-text design. For rule-based lexicons like VADER, text_clean preserves ALL-CAPS, exclamation marks, and emojis because those carry affective intensity. For machine learning, text_lemmatized applies NLTK tokenization, bilingual English-and-Filipino stopword removal, and POS-aware WordNet lemmatization—while explicitly preserving critical negations such as not, hindi, di, wala, dili, and huwag.
The bottom table shows three real examples from our corpus, including how 'bludgeoning' normalizes to 'bludgeon' and how 'wala' survives stopword removal in Taglish comments.""",
    )


def build_slide_05(prs):
    """Slide 5: Lexicon Analysis — Overview & Sample Outputs."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "4. Lexicon Analysis (Task 3)", "VADER, TextBlob & AFINN Overview and Real Sample Outputs")

    # Left: Distribution Chart
    add_card(slide, MARGIN, Inches(1.10), Inches(5.35), Inches(5.78), accent_color=NAVY)
    add_textbox(slide, Inches(0.68), Inches(1.22), Inches(5.0), Inches(0.30), text="Full-Corpus Lexicon Sentiment Distribution (n = 11,969)", font_size=12, bold=True, color=NAVY)
    add_image_fit(slide, CHARTS_DIR / "lexicon_sentiment_distribution.png", Inches(0.62), Inches(1.62), Inches(5.11), Inches(3.25))
    add_bullets(
        slide,
        Inches(0.68),
        Inches(4.98),
        Inches(5.00),
        Inches(1.78),
        [
            ("Massive Neutral Inflation: ", "TextBlob labels 75.5% (9,042) Neutral, AFINN 62.7% (7,507), and VADER 44.6% (5,342)."),
            ("Negative Under-Detection: ", "Lexicons predict only 6.9%–18.2% Negative, far below the ~70% human gold rate."),
            ("VADER Emoji/Punctuation Bias: ", "VADER predicts 38.1% Positive due to emojis and polite English words inside ironic posts."),
        ],
        font_size=10.5,
        space_after=6,
    )

    # Right: Curated Sample Outputs Table
    add_card(slide, Inches(6.05), Inches(1.10), Inches(6.78), Inches(4.30), accent_color=POS_TEAL)
    add_textbox(slide, Inches(6.23), Inches(1.22), Inches(6.42), Inches(0.30), text="Curated Real-Comment Scores (deliverables/lexicon_results.csv vs. ML)", font_size=12, bold=True, color=NAVY)

    samp_headers = ["Case & Real Comment Snippet", "VADER", "TextBlob", "AFINN", "ML"]
    samp_rows = [
        [
            "1. English Success:\n\"The TRUTH WILL SET US FREE!!!! GOD BLESS\"",
            "+0.94\nPos",
            "+0.98\nPos",
            "+4\nPos",
            "Pos",
        ],
        [
            "2. English Nuance:\n\"Glaring as the sun that he is lying.\"",
            "-0.53\nNeg",
            "0.00\nNeu",
            "0\nNeu",
            "Neg",
        ],
        [
            "3. Tagalog Blindness:\n\"Kitang kita naman... nalulon na rin sila sa KASAMAAN.\"",
            "0.00\nNeu",
            "0.00\nNeu",
            "0\nNeu",
            "Neg",
        ],
        [
            "4. Mocking-Emoji Trap:\n\"gusto nila ipamukha sa inyo na inutil kayo\U0001f602\"",
            "+0.44\nPos",
            "0.00\nNeu",
            "0\nNeu",
            "Neg",
        ],
    ]
    add_table(
        slide,
        Inches(6.23),
        Inches(1.58),
        Inches(6.42),
        Inches(3.68),
        samp_headers,
        samp_rows,
        [Inches(3.54), Inches(0.75), Inches(0.78), Inches(0.70), Inches(0.65)],
        font_size=9.5,
        header_font_size=10,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
    )

    # Bottom Right Callout
    add_card(slide, Inches(6.05), Inches(5.55), Inches(6.78), Inches(1.33), fill_color=SOFT_RED, border_color=NEG_RED)
    add_textbox(slide, Inches(6.23), Inches(5.65), Inches(6.42), Inches(0.28), text="Why Lexicon Scores Diverge on Real Comments", font_size=11.5, bold=True, color=NEG_RED)
    add_textbox(
        slide,
        Inches(6.23),
        Inches(5.95),
        Inches(6.42),
        Inches(0.85),
        text="English lexicons succeed on overt English praise (Case 1) and VADER catches 'lying' (Case 2). However, Tagalog moral condemnation like 'KASAMAAN' receives 0.00 across all three lexicons (Case 3), and a mocking '\U0001f602' emoji flips 'inutil kayo' into a +0.44 Positive score in VADER (Case 4).",
        font_size=10.5,
        color=TEXT_DARK,
        line_spacing=1.18,
    )

    add_footer(slide, 5)
    set_notes(
        slide,
        """[Presenter: John Jaybird Casia | Slide 5/13]
Moving to Stage 3, we evaluated three standalone English sentiment lexicons—VADER, TextBlob, and AFINN—across all 11,969 clean comments.
As seen in the left chart, all three lexicons heavily over-predict Neutral: TextBlob marks 75.5% of the corpus Neutral, AFINN 62.7%, and VADER 44.6%. Meanwhile, VADER predicts 38.1% Positive despite overwhelmingly critical public commentary.
The table on the right explains why using four real comments from lexicon_results.csv. All tools agree on overt English praise ('The TRUTH WILL SET US FREE!!!! GOD BLESS'), and VADER catches 'lying' in Case 2. But in Case 3, strong Tagalog condemnation ('nalulon na rin sila sa KASAMAAN') scores 0.00 Neutral across all three lexicons. Even worse, in Case 4, a laughing emoji 😂 causes VADER to misclassify the insult 'inutil kayo' as +0.44 Positive.""",
    )


def build_slide_06(prs):
    """Slide 6: Lexicon Analysis — English-Lexicon Blindness."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "4. Lexicon Analysis — Diagnostic Deep Dive", "English-Lexicon Blindness & Low Inter-Lexicon Agreement")

    # Left Chart: Neutral Rate by Language
    add_card(slide, MARGIN, Inches(1.10), Inches(6.90), Inches(4.02), accent_color=NAVY)
    add_textbox(slide, Inches(0.68), Inches(1.20), Inches(6.54), Inches(0.28), text="Neutral Classification Rate by Language Bucket (%)", font_size=12, bold=True, color=NAVY)
    add_image_fit(slide, CHARTS_DIR / "lexicon_neutral_by_language.png", Inches(0.62), Inches(1.52), Inches(6.66), Inches(3.48))

    # Right Chart: Agreement Matrix
    add_card(slide, Inches(7.58), Inches(1.10), Inches(5.25), Inches(4.02), accent_color=NEG_RED)
    add_textbox(slide, Inches(7.76), Inches(1.20), Inches(4.90), Inches(0.28), text="Inter-Lexicon Agreement & Cohen's \u03ba Matrix", font_size=12, bold=True, color=NAVY)
    add_image_fit(slide, CHARTS_DIR / "lexicon_agreement_matrix.png", Inches(7.70), Inches(1.52), Inches(5.01), Inches(3.48))

    # Bottom 3 Insight Cards
    insights = [
        (
            "English \u2192 Tagalog Neutral Spike",
            "Neutral rates jump sharply from English (25.3% VADER, 33.7% AFINN, 51.7% TextBlob) to Filipino/Tagalog (51.2% VADER, 72.7% AFINN, 82.3% TextBlob) due to out-of-vocabulary words.",
            NEG_RED,
        ),
        (
            "Low Inter-Lexicon Kappa (0.29–0.48)",
            "Pairwise Cohen's \u03ba is only 0.290 (VADER–TextBlob), 0.451 (TextBlob–AFINN), and 0.477 (VADER–AFINN). Unanimous 3-way agreement is just 52.0% (6,226 comments).",
            NAVY,
        ),
        (
            "Taglish & TextBlob Lemma Consistency",
            "Taglish shows lower Neutrality (21.5%–55.2%) only when embedded English words fire. TextBlob clean vs. lemmatized labels match 95.2%, confirming OOV—not cleaning—drives failure.",
            POS_TEAL,
        ),
    ]
    w_ins = Inches(3.97)
    gap = Inches(0.21)
    for idx, (title, body, col) in enumerate(insights):
        x = MARGIN + idx * (w_ins + gap)
        add_card(slide, x, Inches(5.28), w_ins, Inches(1.62), accent_color=col)
        add_textbox(slide, x + Inches(0.14), Inches(5.40), w_ins - Inches(0.28), Inches(0.30), text=title, font_size=12, bold=True, color=col)
        add_textbox(slide, x + Inches(0.14), Inches(5.74), w_ins - Inches(0.28), Inches(1.06), text=body, font_size=10.5, color=TEXT_DARK, line_spacing=1.18)

    add_footer(slide, 6)
    set_notes(
        slide,
        """[Presenter: John Jaybird Casia | Slide 6/13]
These two diagnostic charts prove why English lexicons fail on our dataset.
On the left, when we disaggregate Neutral rates by language bucket, Neutral classifications spike dramatically from English—where VADER is 25.3% Neutral—to Filipino/Tagalog, where VADER reaches 51.2%, AFINN 72.7%, and TextBlob 82.3% Neutral. Bisaya and other regional languages show the same 45% to 76% Neutral inflation.
On the right, pairwise agreement among the three lexicons is weak: Cohen's kappa ranges only from 0.290 between VADER and TextBlob up to 0.477 between VADER and AFINN, with just 52.0% unanimous 3-way agreement. Because Tagalog affective words like magnanakaw, sinungaling, and nakakahiya are absent from English dictionaries, lexicons systematically mislabel strong emotion as Neutral.""",
    )


def build_slide_07(prs):
    """Slide 7: ML-Based Analysis — 5-Member Gold Standard & TF-IDF Setup."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "5. ML-Based Analysis — Gold Standard & Setup", "5-Member Human Gold Standard (Fleiss' \u03ba = 0.8409) & Leak-Free TF-IDF")

    # Left Card: 5-Member Human Gold Standard
    add_card(slide, MARGIN, Inches(1.10), Inches(6.05), Inches(5.78), accent_color=POS_TEAL)
    add_textbox(slide, Inches(0.70), Inches(1.24), Inches(5.65), Inches(0.34), text="Why 5-Member Native Annotation Beats Shortcuts", font_size=14.5, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(0.70),
        Inches(1.64),
        Inches(5.65),
        Inches(2.30),
        [
            ("No Auto-Translation Distortion: ", "Preserves Philippine idioms, Taglish code-switching, and courtroom sarcasm lost in machine translation."),
            ("No Circular Pseudo-Labels: ", "Avoids training ML on noisy VADER labels; ground truth reflects native Filipino political comprehension."),
            ("Stratified 1,050-Comment Sample: ", "Covers all 4 language buckets (50 shared calibration + 200 unique rows per member; 250 rows each)."),
        ],
        font_size=11.5,
        space_after=8,
    )

    # IAA Metrics Sub-table
    iaa_headers = ["Gold Standard Metric (inter_annotator_report.txt)", "Verified Value"]
    iaa_rows = [
        ["Merged Gold Standard Rows", "1,050 comments"],
        ["5-Rater Fleiss' Kappa (50 shared items)", "0.8409 (Almost Perfect)"],
        ["Pairwise Cohen's Kappa Range", "0.7850 – 0.9178"],
        ["Pairwise Raw Match Range", "90.0% – 96.0%"],
        ["Calibration Tie-Breaks Resolved", "0 ties"],
        ["Label Split (Neg / Neu / Pos)", "739 (70.4%) / 213 (20.3%) / 98 (9.3%)"],
    ]
    add_table(
        slide,
        Inches(0.70),
        Inches(4.02),
        Inches(5.65),
        Inches(2.65),
        iaa_headers,
        iaa_rows,
        [Inches(3.45), Inches(2.20)],
        font_size=10,
        header_font_size=10.5,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT],
        highlight_row_idx=1,
    )

    # Right Card: Leak-Free Supervised TF-IDF Pipeline
    add_card(slide, Inches(6.75), Inches(1.10), Inches(6.08), Inches(5.78), accent_color=NAVY)
    add_textbox(slide, Inches(6.95), Inches(1.24), Inches(5.68), Inches(0.34), text="Leak-Free Supervised TF-IDF Modeling Pipeline", font_size=14.5, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(6.95),
        Inches(1.66),
        Inches(5.68),
        Inches(2.55),
        [
            ("Zero-Leakage Split: ", "Stratified 80/20 split on deduplicated lemmatized text: 840 Train / 210 Held-Out Test, verified 0 text overlap."),
            ("TF-IDF Feature Extraction: ", "Word n-grams (1, 2) with sublinear_tf=True and max_features=10,000, fitted strictly inside training folds."),
            ("5-Fold Stratified GridSearchCV: ", "Tuned on the 840-row training split only using Macro-F1 to handle class imbalance (70.4% Neg vs. 9.3% Pos)."),
        ],
        font_size=11.5,
        space_after=8,
    )

    ml_setup_headers = ["Model / Ablation", "Best Hyperparameters", "5-Fold CV Macro-F1"]
    ml_setup_rows = [
        ["Logistic Regression (Primary)\nclass_weight='balanced'", "C = 0.1", "0.5266 \u00b1 0.0200"],
        ["Multinomial Naive Bayes\n(Probabilistic Baseline)", "alpha = 0.1", "0.4633 \u00b1 0.0411"],
        ["LogReg Word+Char Ablation\nword(1,2) + char_wb(3,5)", "C = 0.1", "Test Macro-F1: 0.5307"],
    ]
    add_table(
        slide,
        Inches(6.95),
        Inches(4.32),
        Inches(5.68),
        Inches(2.35),
        ml_setup_headers,
        ml_setup_rows,
        [Inches(2.40), Inches(1.50), Inches(1.78)],
        font_size=10,
        header_font_size=10.5,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT],
        highlight_row_idx=0,
    )

    add_footer(slide, 7)
    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 7/13]
To overcome English lexicon blindness without introducing machine-translation errors or circular VADER pseudo-labels, all five group members manually annotated a stratified sample of 1,050 comments spanning all four language buckets.
Each member labeled 250 rows: 200 unique rows plus 50 shared calibration items. On the shared calibration set, we achieved a 5-rater Fleiss' kappa of 0.8409—which falls in Landis and Koch's 'Almost Perfect Agreement' tier—with 90% to 96% pairwise agreement and zero tie-breaks required.
On the right, we enforced a strict zero-leakage split: 840 training comments and 210 held-out test comments with verified zero text overlap. Using word 1-to-2-gram TF-IDF features and 5-fold stratified cross-validation, balanced Logistic Regression achieved 0.5266 CV Macro-F1 while Multinomial Naive Bayes reached 0.4633.""",
    )


def build_slide_08(prs):
    """Slide 8: ML-Based Analysis — Confusion Matrices."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "5. ML-Based Analysis — Error Analysis", "Held-Out Test Confusion Matrices: Logistic Regression vs. Multinomial NB")

    # Main Confusion Matrix Card
    add_card(slide, MARGIN, Inches(1.10), CONTENT_W, Inches(4.08), accent_color=NAVY)
    add_image_fit(slide, DELIVERABLES_DIR / "confusion_matrix.png", Inches(0.65), Inches(1.22), Inches(12.03), Inches(3.84))

    # Bottom Highlight Strip (2 cards)
    add_card(slide, MARGIN, Inches(5.32), Inches(6.05), Inches(1.58), fill_color=SOFT_BLUE, accent_color=NAVY)
    add_textbox(slide, Inches(0.68), Inches(5.44), Inches(5.70), Inches(0.30), text="Multinomial Naive Bayes: Accuracy Leader (71.9%)", font_size=12.5, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(0.68),
        Inches(5.78),
        Inches(5.70),
        Inches(1.05),
        [
            ("High Majority Recall: ", "Captures 94.6% of Negative comments (140/148) \u2192 71.9% overall Accuracy & 0.665 Weighted-F1."),
            ("Minority Trade-off: ", "Predicts only 26.3% of Positive (5/19) and 14.0% of Neutral (6/43) comments (Macro-F1 = 0.471)."),
        ],
        font_size=10.5,
        space_after=4,
    )

    add_card(slide, Inches(6.78), Inches(5.32), Inches(6.05), Inches(1.58), fill_color=SOFT_TEAL, accent_color=POS_TEAL)
    add_textbox(slide, Inches(6.96), Inches(5.44), Inches(5.70), Inches(0.30), text="Balanced Logistic Regression: Primary Model (Macro-F1 0.524)", font_size=12.5, bold=True, color=POS_TEAL)
    add_bullets(
        slide,
        Inches(6.96),
        Inches(5.78),
        Inches(5.70),
        Inches(1.05),
        [
            ("Minority Class Sensitivity: ", "class_weight='balanced' lifts Positive recall to 63.2% (12/19) and Neutral recall to 30.2% (13/43)."),
            ("Fairer Affective Balance: ", "64.8% Accuracy with 0.524 Macro-F1; prevents minority civic support from being erased by the Negative majority."),
        ],
        font_size=10.5,
        space_after=4,
    )

    add_footer(slide, 8)
    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 8/13]
Here are the confusion matrices on the identical 210-comment held-out test set.
Notice the classic precision-recall trade-off under class imbalance. Multinomial Naive Bayes leads in raw accuracy at 71.9% and weighted F1 at 0.665 because it correctly captures 140 out of 148 Negative comments—94.6% recall. However, it misses nearly three-quarters of Positive comments (only 26.3% recall) and 86% of Neutral comments.
By contrast, our primary model—Logistic Regression with balanced class weights—achieves the highest Macro-F1 among primary models at 0.524 by boosting Positive recall to 63.2% (12 out of 19) and Neutral recall to 30.2%. In affective analysis of imbalanced political speech, preserving minority positive and neutral voices is crucial.""",
    )


def build_slide_09(prs):
    """Slide 9: Comparison — Lexicons vs. ML Head-to-Head."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "6. Comparative Benchmark", "Lexicons vs. Supervised TF-IDF ML on Identical 20% Test Split (n = 210)")

    # Left: Model Comparison Chart + Callout
    add_card(slide, MARGIN, Inches(1.10), Inches(6.15), Inches(5.78), accent_color=NAVY)
    add_textbox(slide, Inches(0.68), Inches(1.22), Inches(5.80), Inches(0.30), text="Held-Out Test Performance (deliverables/charts/model_comparison_f1.png)", font_size=11.5, bold=True, color=NAVY)
    add_image_fit(slide, CHARTS_DIR / "model_comparison_f1.png", Inches(0.62), Inches(1.58), Inches(5.91), Inches(3.25))

    add_rect(slide, Inches(0.68), Inches(4.98), Inches(5.79), Inches(1.72), fill_color=SOFT_TEAL, border_color=POS_TEAL, border_pt=1.0)
    add_textbox(slide, Inches(0.84), Inches(5.08), Inches(5.48), Inches(0.28), text="Headline Benchmark Takeaway", font_size=12, bold=True, color=POS_TEAL)
    add_bullets(
        slide,
        Inches(0.84),
        Inches(5.40),
        Inches(5.48),
        Inches(1.22),
        [
            (">2\u00d7 Accuracy Gain: ", "MNB (71.9%) and LogReg (64.8%) more than double every English lexicon (23.3%–31.4%)."),
            ("+0.20 Macro-F1 Boost: ", "LogReg (0.524) and Word+Char ablation (0.531) far exceed AFINN (0.320), VADER (0.290), and TextBlob (0.233)."),
        ],
        font_size=10.5,
        space_after=5,
    )

    # Right: Clean 6-Row Table
    add_card(slide, Inches(6.85), Inches(1.10), Inches(5.98), Inches(5.78), accent_color=POS_TEAL)
    add_textbox(slide, Inches(7.03), Inches(1.22), Inches(5.62), Inches(0.30), text="Exact Head-to-Head Metrics (deliverables/ml_results.txt)", font_size=12, bold=True, color=NAVY)

    comp_headers = ["Method", "Accuracy", "Macro-P", "Macro-R", "Macro-F1", "Wtd-F1"]
    comp_rows = [
        ["VADER (Lexicon)", "30.0%", "0.402", "0.431", "0.290", "0.316"],
        ["TextBlob (Lexicon)", "23.3%", "0.343", "0.398", "0.233", "0.181"],
        ["AFINN (Lexicon)", "31.4%", "0.396", "0.475", "0.320", "0.308"],
        ["Multinomial NB (TF-IDF)", "71.9%", "0.591", "0.450", "0.471", "0.665"],
        ["Logistic Regression (TF-IDF)", "64.8%", "0.507", "0.561", "0.524", "0.650"],
        ["LogReg Word+Char Ablation", "64.3%", "0.510", "0.563", "0.531", "0.646"],
    ]
    add_table(
        slide,
        Inches(7.03),
        Inches(1.62),
        Inches(5.62),
        Inches(3.45),
        comp_headers,
        comp_rows,
        [Inches(2.12), Inches(0.72), Inches(0.70), Inches(0.70), Inches(0.72), Inches(0.66)],
        font_size=9.5,
        header_font_size=10,
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_row_idx=4,
    )

    add_bullets(
        slide,
        Inches(7.03),
        Inches(5.24),
        Inches(5.62),
        Inches(1.50),
        [
            ("Why ML Wins: ", "Learns Philippine courtroom & Taglish n-grams directly from data while retaining negations (hindi, wala, di)."),
            ("Char N-Gram Bonus: ", "Adding char_wb(3,5) nudges Macro-F1 to 0.531 by handling spelling variants (walang/wlang, nlng)."),
        ],
        font_size=10.5,
        space_after=6,
    )

    add_footer(slide, 9)
    set_notes(
        slide,
        """[Presenter: John Cyril Espina | Slide 9/13]
Comparing all six approaches head-to-head on the exact same 210-comment held-out gold test set makes the performance gap unmistakable.
Every standalone English lexicon performs poorly: TextBlob achieves 23.3% accuracy and 0.233 Macro-F1, VADER 30.0% accuracy and 0.290 Macro-F1, and AFINN 31.4% accuracy and 0.320 Macro-F1.
In contrast, supervised TF-IDF models more than double accuracy and jump by over 20 points in Macro-F1: Multinomial Naive Bayes hits 71.9% accuracy and 0.665 weighted F1, while balanced Logistic Regression achieves 0.524 Macro-F1, and adding character n-grams in our ablation pushes Macro-F1 further to 0.531 by capturing informal Filipino spelling variants.""",
    )


def build_slide_10(prs):
    """Slide 10: Discussion — Interpretable Features & Domain Patterns."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "7. Discussion — Features & Platform Patterns", "Domain Semantics: Mocking Laughter & Cross-Platform Affect")

    # Top Row: Top TF-IDF Features Chart + Feature Spotlight Card
    add_card(slide, MARGIN, Inches(1.08), Inches(7.75), Inches(2.82), accent_color=NAVY)
    add_image_fit(slide, CHARTS_DIR / "top_tfidf_features.png", Inches(0.62), Inches(1.16), Inches(7.51), Inches(2.66))

    add_card(slide, Inches(8.42), Inches(1.08), Inches(4.41), Inches(2.82), fill_color=SOFT_RED, accent_color=NEG_RED)
    add_textbox(slide, Inches(8.58), Inches(1.20), Inches(4.10), Inches(0.30), text="Feature Spotlight: Irony vs. Praise", font_size=12.5, bold=True, color=NEG_RED)
    add_bullets(
        slide,
        Inches(8.58),
        Inches(1.55),
        Inches(4.10),
        Inches(2.25),
        [
            ("#1 Negative Cue = 'hahaha': ", "Along with hahahaha, walang, wala, puro, hindi, pera—laughter signals political mockery, not joy."),
            ("Positive Civic Praise: ", "atty, tama, vp, diokno, bless, god bless, kudos, galing, matapang reward articulate legal performance."),
            ("Neutral Procedural Terms: ", "preside, senate, officer, sino, preside officer mark factual Q&A."),
        ],
        font_size=10.5,
        space_after=5,
    )

    # Bottom Row: Platform Sentiment Comparison Chart + Platform Contrast Card
    add_card(slide, MARGIN, Inches(4.04), Inches(7.75), Inches(2.84), accent_color=POS_TEAL)
    add_image_fit(slide, CHARTS_DIR / "platform_sentiment_comparison.png", Inches(0.62), Inches(4.12), Inches(7.51), Inches(2.68))

    add_card(slide, Inches(8.42), Inches(4.04), Inches(4.41), Inches(2.84), fill_color=SOFT_BLUE, accent_color=NAVY)
    add_textbox(slide, Inches(8.58), Inches(4.16), Inches(4.10), Inches(0.30), text="Full-Corpus & Platform Distribution", font_size=12.5, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(8.58),
        Inches(4.52),
        Inches(4.10),
        Inches(2.25),
        [
            ("Full Corpus (n = 11,969): ", "66.8% Negative (7,993), 20.4% Neutral (2,436), 12.9% Positive (1,540)."),
            ("YouTube (n = 11,102): ", "67.6% Negative, 19.2% Neutral, 13.2% Positive — polarized, reactive news audience."),
            ("Reddit r/Philippines (n = 867): ", "55.9% Negative, 35.2% Neutral, 8.9% Positive — higher Neutral share from legal & procedural commentary."),
        ],
        font_size=10.5,
        space_after=6,
    )

    add_footer(slide, 10)
    set_notes(
        slide,
        """[Presenter: Glenn Mark Anino | Slide 10/13]
Now let's examine what our interpretable ML model actually learned and how sentiment differs across platforms.
In the top chart, the single strongest Negative TF-IDF feature is 'hahaha'—followed by 'walang', 'wala', 'puro', 'hindi', and 'pera'. In Philippine political discourse, laughter rarely signals happiness; it expresses cynical mockery. Conversely, Positive features like 'atty', 'tama', 'god bless', 'kudos', and 'galing' reflect admiration for articulate legal arguments.
In the bottom chart, across all 11,969 comments, full-corpus predictions are 66.8% Negative, 20.4% Neutral, and 12.9% Positive. Comparing platforms, YouTube is noticeably more polarized at 67.6% Negative, whereas Reddit r/Philippines has a much higher Neutral share at 35.2% because commenters spend more time explaining constitutional rules and Senate procedures.""",
    )


def build_slide_11(prs):
    """Slide 11: Discussion — Temporal Trends, Affective Cues & Challenges."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "7. Discussion — Dynamics & Challenges", "Temporal Sentiment Shifts, Paralinguistic Cues & Domain Challenges")

    # Left Top: Temporal Trend Chart
    add_card(slide, MARGIN, Inches(1.08), Inches(7.35), Inches(2.82), accent_color=NAVY)
    add_image_fit(slide, CHARTS_DIR / "temporal_sentiment_trend.png", Inches(0.62), Inches(1.16), Inches(7.11), Inches(2.66))

    # Left Bottom: Affective Cues Chart
    add_card(slide, MARGIN, Inches(4.04), Inches(7.35), Inches(2.84), accent_color=POS_TEAL)
    add_image_fit(slide, CHARTS_DIR / "affective_cues_by_sentiment.png", Inches(0.62), Inches(4.12), Inches(7.11), Inches(2.68))

    # Right: Challenges Card
    add_card(slide, Inches(8.05), Inches(1.08), Inches(4.78), Inches(5.80), accent_color=NEG_RED)
    add_textbox(slide, Inches(8.23), Inches(1.22), Inches(4.42), Inches(0.32), text="Key Affective & NLP Challenges", font_size=14, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(8.23),
        Inches(1.64),
        Inches(4.42),
        Inches(5.10),
        [
            ("1. 89.6% Non-Pure-English Code-Switching: ", "71.8% Tagalog, 11.7% Taglish, and 6.1% Bisaya/Other frequently mix languages mid-clause, defeating English-only word lists."),
            ("2. Sarcasm & Mocking Laughter: ", "Irony ('galing magpalusot haha') and laughing emojis (\U0001f602) flip literal polarity in rule-based scorers."),
            ("3. Informal Spelling Variants: ", "Contracted SMS spellings (walang/wlang, nlng, cya, pra) fragment word unigrams—partially mitigated by char_wb n-grams."),
            ("4. Single-Megathread Reddit Window: ", "Reddit snapshot (1uophc7, Jul 6–7, 2026) reflects one live hearing window versus multi-month YouTube coverage (Jun–Nov 2026)."),
            ("5. Class Imbalance (70.4% Neg): ", "Strong negative skew compresses Neutral/Positive boundaries, lowering minority-class precision."),
        ],
        font_size=11,
        space_after=10,
    )

    add_footer(slide, 11)
    set_notes(
        slide,
        """[Presenter: Glenn Mark Anino | Slide 11/13]
Looking at temporal dynamics and paralinguistic cues on the left, Negative sentiment remains persistently high across trial hearing spikes from June through November 2026, while paralinguistic markers—exclamation marks, ALL-CAPS ratio, and emoji frequency—vary systematically across Negative, Neutral, and Positive comments.
On the right, we summarize five core challenges observed in this study: first, 89.6% of comments are non-pure-English code-switched discourse; second, political sarcasm and mocking laughter emojis reverse literal sentiment; third, informal Philippine spelling variants like 'wlang' or 'nlng' fragment word-level vocabularies; fourth, our Reddit sample captures a single July megathread window compared to multi-month YouTube coverage; and fifth, heavy Negative class skew at 70.4% makes Neutral and Positive boundary separation challenging.""",
    )


def build_slide_12(prs):
    """Slide 12: Conclusion & Relation to Affective Computing."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "8. Conclusion & Affective Computing", "Synthesizing Empirical Findings with Picard (1997)")

    # Top Empirical Synthesis Banner
    add_card(slide, MARGIN, Inches(1.10), CONTENT_W, Inches(1.22), fill_color=NAVY, border_color=NAVY)
    add_textbox(slide, Inches(0.72), Inches(1.22), Inches(11.9), Inches(0.28), text="EMPIRICAL CONCLUSION", font_size=11, bold=True, color=POS_TEAL)
    add_textbox(
        slide,
        Inches(0.72),
        Inches(1.52),
        Inches(11.9),
        Inches(0.68),
        text="On 11,969 multilingual Philippine impeachment comments, standalone English lexicons fail (23.3%–31.4% Accuracy; 44.6%–75.5% Neutrality), whereas supervised TF-IDF ML grounded on a 5-member Human Gold Standard (\u03ba = 0.8409) more than doubles performance (71.9% Accuracy MNB; 0.524 Macro-F1 LogReg).",
        font_size=13,
        bold=True,
        color=WHITE,
        line_spacing=1.2,
    )

    # 3 Pillars Tying to Picard (1997)
    pillars = [
        (
            "Pillar 1",
            "Cultural & Linguistic Relativity of Affect",
            NAVY,
            [
                "Picard (1997) emphasizes that affective expression is shaped by cultural and social context.",
                "In the Philippines, civic anger and hope flow through Tagalog, Taglish, and Bisaya (89.6% of corpus).",
                "Off-the-shelf English lexicons exhibit cultural-linguistic blindness, defaulting intense Filipino outrage to Neutral (51.2%–82.3%).",
            ],
        ),
        (
            "Pillar 2",
            "Paralinguistic Signals in Text",
            POS_TEAL,
            [
                "Affective Computing studies non-verbal arousal signals—in text, ALL-CAPS, exclamation marks, and emojis act as digital prosody.",
                "Our dual-text pipeline preserves these cues in text_clean while normalizing lexical tokens in text_lemmatized.",
                "However, mocking emojis (\U0001f602) and 'hahaha' show that arousal signals require pragmatic context, not naive positive weights.",
            ],
        ),
        (
            "Pillar 3",
            "Context & Human-in-the-Loop Affective AI",
            NEG_RED,
            [
                "Political irony, courtroom catchphrases, and retained negations (not, hindi, wala, dili) require context-aware supervised models.",
                "High-agreement native human annotation (Fleiss' \u03ba = 0.8409) provides the cultural grounding machine learning needs.",
                "Future work: Multilingual transformers (XLM-R / Tagalog RoBERTa) with balanced sampling for minority Positive/Neutral nuances.",
            ],
        ),
    ]

    p_w = Inches(3.94)
    p_gap = Inches(0.255)
    for idx, (tag, heading, col, bullets) in enumerate(pillars):
        x = MARGIN + idx * (p_w + p_gap)
        add_card(slide, x, Inches(2.55), p_w, Inches(4.32), accent_color=col)
        add_textbox(slide, x + Inches(0.18), Inches(2.72), p_w - Inches(0.36), Inches(0.26), text=tag.upper(), font_size=10.5, bold=True, color=col)
        add_textbox(slide, x + Inches(0.18), Inches(3.00), p_w - Inches(0.36), Inches(0.60), text=heading, font_size=14.5, bold=True, color=NAVY, line_spacing=1.12)
        add_rect(slide, x + Inches(0.18), Inches(3.66), p_w - Inches(0.36), Inches(0.02), fill_color=DIVIDER)
        add_bullets(slide, x + Inches(0.18), Inches(3.80), p_w - Inches(0.36), Inches(2.90), bullets, font_size=11, space_after=8)

    add_footer(slide, 12)
    set_notes(
        slide,
        """[Presenter: Glenn Mark Anino | Slide 12/13]
To conclude, our study proves empirically that off-the-shelf English lexicons cannot reliably measure civic emotion in multilingual Philippine social media, whereas supervised TF-IDF models trained on native human labels more than double accuracy and macro-F1.
Connecting directly back to Rosalind Picard's foundational 1997 work on Affective Computing, our findings reinforce three pillars.
First, Cultural and Linguistic Relativity of Affect: emotion expression in the Philippines is deeply bilingual and culturally grounded, causing English dictionaries to fail on 89.6% of our corpus. Second, Paralinguistic Signals in Text: capitalization, punctuation, and emojis serve as digital prosody, though mocking laughter shows they must be interpreted in context. Third, Context and Human-in-the-Loop Affective AI: resolving sarcasm and negations requires supervised learning anchored in high-agreement native annotation like our 0.8409 Fleiss' kappa gold standard.""",
    )


def build_slide_13(prs):
    """Slide 13: References."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "9. References & Repository", "APA 7th Edition Citations & Reproducible Artifact Links")

    # References Card
    add_card(slide, MARGIN, Inches(1.10), CONTENT_W, Inches(4.25), accent_color=NAVY)
    add_textbox(slide, Inches(0.70), Inches(1.24), Inches(11.9), Inches(0.32), text="Academic & Technical References (APA 7th Edition)", font_size=14, bold=True, color=NAVY)

    refs = [
        "Hutto, C. J., & Gilbert, E. (2014). VADER: A parsimonious rule-based model for sentiment analysis of social media text. Proceedings of the International AAAI Conference on Web and Social Media (ICWSM), 8(1), 216\u2013225.",
        "Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. Biometrics, 33(1), 159\u2013174.",
        "Loria, S. (2018). TextBlob: Simplified text processing (Version 0.15.3) [Computer software]. https://textblob.readthedocs.io/",
        "Nielsen, F. \u00c5. (2011). A new ANEW: Evaluation of a word list for sentiment analysis in microblogs. Proceedings of the ESWC2011 Workshop on 'Making Sense of Microposts', 93\u201398.",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, \u00c9. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825\u20132830.",
        "Picard, R. W. (1997). Affective Computing. MIT Press.",
    ]
    add_bullets(slide, Inches(0.70), Inches(1.66), Inches(11.9), Inches(3.55), refs, font_size=11.5, space_after=8, bullet_char="")

    # Repository & Reproducibility Card
    add_card(slide, MARGIN, Inches(5.50), CONTENT_W, Inches(1.38), fill_color=SOFT_BLUE, border_color=NAVY, accent_color=POS_TEAL)
    add_textbox(slide, Inches(0.70), Inches(5.62), Inches(11.9), Inches(0.30), text="Project Repository, Reproducibility & Verification", font_size=12.5, bold=True, color=NAVY)
    add_bullets(
        slide,
        Inches(0.70),
        Inches(5.96),
        Inches(11.9),
        Inches(0.85),
        [
            ("GitHub Repository: ", "https://github.com/6reenhorn/sara-impeachment-affective-pit"),
            ("Reproduce & Verify: ", "python run_pipeline.py --mode gold  |  pytest -v tests/verify_deliverables.py  (6/6 ethics, NLP, ML, and annotation checks pass)"),
        ],
        font_size=11,
        space_after=4,
    )

    add_footer(slide, 13)
    set_notes(
        slide,
        """[Presenter: Glenn Mark Anino | Slide 13/13]
Finally, here are our APA 7th edition references covering VADER (Hutto & Gilbert, 2014), AFINN (Nielsen, 2011), TextBlob (Loria, 2018), scikit-learn (Pedregosa et al., 2011), Landis and Koch (1977) for kappa interpretation, and Picard (1997) for Affective Computing.
Our complete code, anonymized deliverables, 5-member gold annotations, and automated verification suite are publicly reproducible in our GitHub repository at github.com/6reenhorn/sara-impeachment-affective-pit. Thank you for listening, and we are now open for questions.""",
    )


def build_presentation():
    """Assemble all 13 slides and write deliverables/CS412_PIT_Presentation.pptx."""
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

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
    for fn in builders:
        fn(prs)

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    print(f"Saved {len(prs.slides)}-slide presentation to {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_presentation()
