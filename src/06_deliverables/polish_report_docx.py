"""
Polish and enhance the Group 5 CS412 Week 14 PIT Report DOCX.

Preserves all official USTP header/footer logos, document styles, and Table 1
clickable hyperlinks while fixing layout/formatting issues and adding A+
analytical enhancements:
  1. Converts floating Google-Docs-exported tables (T01-T12) to inline centered
     tables, removes redundant spacer blank lines, and ensures every table
     caption (Tables 1-12) is single-line left-aligned italic with
     keep_with_next=True directly above its table.
  2. Eliminates the Page 2 gap by starting Table 1 cleanly on Page 2 with
     compact row heights so all 36 rows + footnote fit cleanly, enables
     repeating table header rows (w:tblHeader) and w:cantSplit on all data
     tables (T01-T12), and prevents orphaned captions/headings.
  3. Fixes Page 1 form table school year typo:
     "1st Sem, Sy 2025-2026" -> "1st Sem, SY 2026-2027".
  4. Normalizes Section III ("III. PREPROCESSING TECHNIQUES") and all major
     section/subsection headings onto clean single lines with keep_with_next.
  5. Alphabetizes References strictly A-Z, adds Landis & Koch (1977) (with
     in-text citation in Section 5.1), formats APA hanging indents, and adds
     the clickable GitHub repository URL to Project Evidence.
  A. Adds 1-line italic footnote below Table 1 explaining Video 14 (0 comments).
  B. Embeds lexicon_neutral_by_language.png (Figure 2, Section 4.2) and
     model_comparison_f1.png (Figure 4, Section VI), renumbering Confusion
     Matrices to Figure 3.
  C. Adds a concise sentence in Section 6.2 highlighting Logistic Regression's
     top Negative feature (mocking "hahaha") vs. VADER scoring laughter/😂 as
     Positive.

Idempotent: safe to run multiple times on the same DOCX.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Optional

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DOCX = (
    REPO_ROOT
    / "deliverables"
    / "Group 5 - Vice President Sara Duterte's Impeachment Report.docx"
)
CHARTS_DIR = REPO_ROOT / "deliverables" / "charts"
CHART_NEUTRAL_BY_LANG = CHARTS_DIR / "lexicon_neutral_by_language.png"
CHART_MODEL_COMP_F1 = CHARTS_DIR / "model_comparison_f1.png"

REPO_URL = "https://github.com/6reenhorn/sara-impeachment-affective-pit"

LANDIS_KOCH_TEXT = (
    "Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement "
    "for categorical data. Biometrics, 33(1), 159\u2013174."
)
TABLE1_FOOTNOTE_TEXT = (
    "*Video 14 had comments disabled or unavailable at collection time (0 collected)."
)
FIG2_CAPTION_TEXT = (
    "Figure 2. Neutral classification rate by language bucket across lexicons."
)
FIG3_CAPTION_TEXT = (
    "Figure 3. Confusion matrices for the two primary TF-IDF models on the 210 "
    "held-out comments."
)
FIG4_CAPTION_TEXT = (
    "Figure 4. Held-out test performance comparing lexicons and supervised "
    "TF-IDF models."
)
HAHAHA_SENTENCE = (
    "For example, Logistic Regression\u2019s top Negative feature was mocking "
    "\u201chahaha,\u201d whereas English VADER scores laughter cues and the "
    "\U0001f602 emoji as Positive."
)


def _remove_element(el) -> None:
    parent = el.getparent()
    if parent is not None:
        parent.remove(el)


def _insert_paragraph_after(ref_element, text: str = "", style: Optional[str] = "normal") -> Paragraph:
    """Insert a new <w:p> immediately after ref_element (paragraph or table element)."""
    new_p = OxmlElement("w:p")
    ref_element.addnext(new_p)
    # Locate parent object for python-docx Paragraph wrapper
    # We find the document body wrapper via a helper after creation, or wrap directly
    return new_p


def _wrap_paragraph(p_el, parent_body) -> Paragraph:
    return Paragraph(p_el, parent_body)


def _set_run_font(
    run,
    name: str = "Times New Roman",
    size_pt: Optional[float] = None,
    bold: Optional[bool] = None,
    italic: Optional[bool] = None,
    color_rgb: Optional[tuple[int, int, int]] = None,
) -> None:
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), name)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color_rgb is not None:
        run.font.color.rgb = RGBColor(*color_rgb)


def _add_hyperlink(paragraph: Paragraph, url: str, display_text: str) -> None:
    """Append a clickable external hyperlink to a paragraph in Times New Roman."""
    part = paragraph.part
    r_id = part.relate_to(
        url,
        docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK,
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")
    rPr.append(rFonts)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rPr.append(color)

    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    rPr.append(underline)

    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = display_text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _clean_float_dxa(el) -> None:
    """Normalize Google-Docs float dxa strings like '8895.0' or '0.0' to integer strings."""
    for node in el.iter():
        for attr_name in (qn("w:w"), qn("w:line")):
            val = node.get(attr_name)
            if val is not None and "." in val:
                try:
                    node.set(attr_name, str(int(round(float(val)))))
                except ValueError:
                    pass


def _fix_page1_school_year(doc: docx.Document) -> None:
    """Fix 3: Update '1st Sem, Sy 2025-2026' -> '1st Sem, SY 2026-2027' in T00."""
    if not doc.tables:
        return
    t0 = doc.tables[0]
    for row in t0.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                if "2025-2026" in p.text or "Sy " in p.text:
                    for r in p.runs:
                        if "Sy 2025-2026" in r.text:
                            r.text = r.text.replace("Sy 2025-2026", "SY 2026-2027")
                        elif "SY 2025-2026" in r.text:
                            r.text = r.text.replace("SY 2025-2026", "SY 2026-2027")


def _fix_tables_inline_and_headers(doc: docx.Document) -> None:
    """
    Fix 1 & Fix 2 (table XML):
      - Remove floating positioning (<w:tblpPr>) from all data tables (T01..T12)
        so captions and headings never wrap beside or split around tables.
      - Center data tables inline (<w:jc w:val="center"/>).
      - Enable repeating header row (<w:tblHeader/>) on Row 0 and <w:cantSplit/>
        on every row of T01..T12.
      - Compact Table 1 (T01) slightly so all 36 rows + caption + footnote fit
        cleanly on Page 2.
      - Mark Video 14 with '*' in Table 1 Row 14 Col 4 (preserving hyperlink).
    """
    for ti, table in enumerate(doc.tables):
        tbl = table._element
        _clean_float_dxa(tbl)
        if ti == 0:
            # Keep Page 1 USTP submission form table layout intact
            continue

        tblPr = tbl.find(qn("w:tblPr"))
        if tblPr is None:
            tblPr = OxmlElement("w:tblPr")
            tbl.insert(0, tblPr)

        # Remove floating table properties (root cause of split captions & wrapped headings)
        tblpPr = tblPr.find(qn("w:tblpPr"))
        if tblpPr is not None:
            tblPr.remove(tblpPr)

        # Center table cleanly inline
        jc = tblPr.find(qn("w:jc"))
        if jc is None:
            jc = OxmlElement("w:jc")
            tblPr.append(jc)
        jc.set(qn("w:val"), "center")

        # Configure repeating header row & cantSplit on every row
        for ri, row in enumerate(table.rows):
            tr = row._tr
            trPr = tr.find(qn("w:trPr"))
            if trPr is None:
                trPr = OxmlElement("w:trPr")
                tr.insert(0, trPr)

            # Remove existing tblHeader / cantSplit (Google Docs sets val="0")
            for tag in ("w:tblHeader", "w:cantSplit"):
                for existing in trPr.findall(qn(tag)):
                    trPr.remove(existing)

            # Prevent mid-row page splits
            trPr.append(OxmlElement("w:cantSplit"))

            # Repeat header row across page breaks
            if ri == 0:
                trPr.append(OxmlElement("w:tblHeader"))

            # Keep small data tables (T02-T12) together on a single page so
            # 3-7 row tables never awkwardly split 1 row across a page break
            if ti >= 2 and len(table.rows) <= 10 and ri < len(table.rows) - 1:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        p.paragraph_format.keep_with_next = True

            # Compact Table 1 so all 36 rows + caption + footnote fit cleanly on Page 2
            if ti == 1:
                trHeight = trPr.find(qn("w:trHeight"))
                if trHeight is not None:
                    trHeight.set(qn("w:val"), "230")
                    trHeight.set(qn("w:hRule"), "atLeast")
                for cell in row.cells:
                    tcPr = cell._tc.find(qn("w:tcPr"))
                    if tcPr is not None:
                        tcMar = tcPr.find(qn("w:tcMar"))
                        if tcMar is not None:
                            for side in ("w:top", "w:bottom"):
                                s = tcMar.find(qn(side))
                                if s is not None:
                                    s.set(qn("w:w"), "15")
                    for p in cell.paragraphs:
                        p.paragraph_format.space_before = Pt(0.5)
                        p.paragraph_format.space_after = Pt(0.5)
                        p.paragraph_format.line_spacing = 1.0
                        for r in p.runs:
                            r.font.size = Pt(9.5)
                        # Also size runs inside hyperlinks in Col 4
                        for hl in p._p.findall(qn("w:hyperlink")):
                            for r_el in hl.findall(qn("w:r")):
                                rPr = r_el.find(qn("w:rPr"))
                                if rPr is None:
                                    rPr = OxmlElement("w:rPr")
                                    r_el.insert(0, rPr)
                                for sz_tag in ("w:sz", "w:szCs"):
                                    sz = rPr.find(qn(sz_tag))
                                    if sz is None:
                                        sz = OxmlElement(sz_tag)
                                        rPr.append(sz)
                                    sz.set(qn("w:val"), "19")  # 9.5pt = 19 half-points

        # Add footnote marker '*' right after Video 14 hyperlink in Table 1
        if ti == 1:
            for row in table.rows:
                if len(row.cells) >= 5 and row.cells[0].text.strip() == "14":
                    link_cell = row.cells[4]
                    p = link_cell.paragraphs[0]
                    if "*" not in p.text:
                        r = p.add_run("*")
                        _set_run_font(r, name="Times New Roman", size_pt=9.5)
                    break


def _has_image(p_el) -> bool:
    return len(p_el.findall(".//" + qn("a:blip"))) > 0


def _para_text(p_el) -> str:
    """Extract visible text from <w:t> elements (including inside <w:hyperlink>)."""
    return "".join(t.text or "" for t in p_el.findall(".//" + qn("w:t")))


def _remove_redundant_empty_paragraphs(doc: docx.Document) -> None:
    """
    Remove spacer blank paragraphs left behind from floating tables while
    keeping the cover-page spacing before T00 intact.
    """
    body = doc.element.body
    t0_el = doc.tables[0]._element
    seen_t0 = False
    to_remove = []

    for child in list(body):
        if child is t0_el:
            seen_t0 = True
            continue
        if not seen_t0:
            # Keep original USTP cover header spacing intact
            continue
        if child.tag == qn("w:p"):
            txt = _para_text(child).strip()
            if txt == "" and not _has_image(child):
                to_remove.append(child)

    for el in to_remove:
        _remove_element(el)


def _format_headings_and_captions(doc: docx.Document) -> None:
    """
    Fix 1, Fix 2, and Fix 4:
      - Format ALL table captions (Tables 1-12): LEFT aligned, italic,
        keep_with_next=True, clean spacing directly above table.
      - Put page_break_before=True on Table 1 caption so Table 1 sits cleanly
        on Page 2 with no blank gap.
      - Normalize Section III ("III. PREPROCESSING TECHNIQUES") and all major
        Roman-numeral headings (I.-VII.) to single-line LEFT aligned 14pt bold
        with space_before=Pt(14), space_after=Pt(4), keep_with_next=True.
      - Set LEFT aligned + keep_with_next=True on all subsection headings.
      - Keep figure images attached to their captions (keep_with_next=True).
    """
    major_re = re.compile(r"^(I|II|III|IV|V|VI|VII)\.\s+(.+)$")
    sub_re = re.compile(r"^\d+\.\d+\s+.+$")
    table_cap_re = re.compile(r"^Table\s+(\d+)\.\s*(.+)$")
    inline_subheadings = {"Collection process.", "Language composition.", "Project Evidence"}

    for p in doc.paragraphs:
        txt = p.text.strip()
        pf = p.paragraph_format

        # Keep existing figure image paragraphs attached to their captions
        if _has_image(p._p):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.keep_with_next = True
            pf.space_before = Pt(8)
            pf.space_after = Pt(3)
            continue

        # Table captions (Tables 1-12)
        m_tbl = table_cap_re.match(txt)
        if m_tbl:
            tbl_num = int(m_tbl.group(1))
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.keep_with_next = True
            pf.first_line_indent = None
            pf.left_indent = None
            pf.space_before = Pt(4) if tbl_num == 1 else Pt(10)
            pf.space_after = Pt(4)
            if tbl_num == 1:
                pf.page_break_before = True
            for r in p.runs:
                _set_run_font(r, name="Times New Roman", italic=True)
            continue

        # Major section headings I. .. VII.
        m_maj = major_re.match(txt)
        if m_maj:
            roman, title = m_maj.group(1), m_maj.group(2).strip()
            clean_heading = f"{roman}. {title}"
            p.text = ""
            run = p.add_run(clean_heading)
            _set_run_font(run, name="Times New Roman", size_pt=14.0, bold=True)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.keep_with_next = True
            pf.space_before = Pt(14)
            pf.space_after = Pt(4)
            pf.first_line_indent = None
            continue

        # Numbered subsection headings (2.1 .. 7.2)
        if sub_re.match(txt):
            clean_sub = re.sub(r"^(\d+\.\d+)\s+", r"\1 ", txt)
            p.text = ""
            run = p.add_run(clean_sub)
            _set_run_font(run, name="Times New Roman", size_pt=12.5, bold=True)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.keep_with_next = True
            pf.space_before = Pt(10)
            pf.space_after = Pt(4)
            pf.first_line_indent = None
            continue

        # Unnumbered subheadings ("Collection process.", "Language composition.", "Project Evidence")
        if txt in inline_subheadings:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.keep_with_next = True
            pf.space_before = Pt(10)
            pf.space_after = Pt(4)
            pf.first_line_indent = None
            sz = 12.0 if txt != "Project Evidence" else 12.0
            for r in p.runs:
                _set_run_font(r, name="Times New Roman", size_pt=sz, bold=True)
            continue

        # REFERENCES heading
        if txt == "REFERENCES":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.page_break_before = True
            pf.keep_with_next = True
            pf.space_before = Pt(4)
            pf.space_after = Pt(8)
            for r in p.runs:
                _set_run_font(r, name="Times New Roman", size_pt=14.0, bold=True)
            continue

        # Deliverables lines: add comfortable spacing after tables/figures
        if txt.startswith("Deliverable.") or txt.startswith("Deliverables."):
            pf.space_before = Pt(6)
            pf.space_after = Pt(6)
            continue

        # Existing Figure 1 caption spacing
        if txt.startswith("Figure 1."):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(2)
            pf.space_after = Pt(8)
            continue

        # Renumber Confusion Matrices caption from Figure 2 -> Figure 3
        if "Confusion matrices for the two primary TF-IDF models" in txt:
            p.text = ""
            r = p.add_run(FIG3_CAPTION_TEXT)
            _set_run_font(r, name="Times New Roman", size_pt=10.5, italic=True)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(2)
            pf.space_after = Pt(8)
            continue

        # Add slight space above prose immediately after tables
        if pf.space_before is None and txt and not txt.startswith("Department of") and not txt.startswith("College of") and not txt.startswith("CS 413") and not txt.startswith("Laboratory Manual"):
            pf.space_before = Pt(2)


def _add_table1_footnote(doc: docx.Document) -> None:
    """Enhancement A: Add 1-line italic footnote immediately below Table 1."""
    for p in doc.paragraphs:
        if "Video 14 had comments disabled" in p.text:
            return  # Already present (idempotent)

    t1_el = doc.tables[1]._element
    new_p_el = _insert_paragraph_after(t1_el)
    p = _wrap_paragraph(new_p_el, doc._body)
    p.style = doc.styles["normal"]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.first_line_indent = None
    r = p.add_run(TABLE1_FOOTNOTE_TEXT)
    _set_run_font(r, name="Times New Roman", size_pt=9.5, italic=True)


def _embed_chart_with_caption(
    doc: docx.Document,
    after_element,
    image_path: Path,
    caption_text: str,
    width_in: float = 5.85,
) -> None:
    """Insert a centered chart image + centered italic caption after after_element."""
    if not image_path.exists():
        raise FileNotFoundError(f"Required chart not found: {image_path}")

    # Check idempotency via caption text
    for p in doc.paragraphs:
        if caption_text in p.text:
            return

    img_p_el = _insert_paragraph_after(after_element)
    img_p = _wrap_paragraph(img_p_el, doc._body)
    img_p.style = doc.styles["normal"]
    img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img_p.paragraph_format.keep_with_next = True
    img_p.paragraph_format.space_before = Pt(8)
    img_p.paragraph_format.space_after = Pt(3)
    img_p.paragraph_format.first_line_indent = None
    img_p.add_run().add_picture(str(image_path), width=Inches(width_in))

    cap_p_el = _insert_paragraph_after(img_p_el)
    cap_p = _wrap_paragraph(cap_p_el, doc._body)
    cap_p.style = doc.styles["normal"]
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_p.paragraph_format.space_before = Pt(2)
    cap_p.paragraph_format.space_after = Pt(8)
    cap_p.paragraph_format.first_line_indent = None
    r = cap_p.add_run(caption_text)
    _set_run_font(r, name="Times New Roman", size_pt=10.5, italic=True)


def _embed_enhancement_b_charts(doc: docx.Document) -> None:
    """
    Enhancement B:
      - Embed lexicon_neutral_by_language.png as Figure 2 in Section 4.2
        (directly after Figure 1 caption).
      - Embed model_comparison_f1.png as Figure 4 in Section VI (directly after
        Section 6.1 discussion paragraph).
    """
    fig1_cap = None
    sec61_para = None
    for p in doc.paragraphs:
        if p.text.strip().startswith("Figure 1."):
            fig1_cap = p
        elif "Naive Bayes achieved the highest test accuracy at 71.90%." in p.text:
            sec61_para = p

    if fig1_cap is not None:
        _embed_chart_with_caption(
            doc,
            after_element=fig1_cap._p,
            image_path=CHART_NEUTRAL_BY_LANG,
            caption_text=FIG2_CAPTION_TEXT,
            width_in=5.85,
        )

    if sec61_para is not None:
        _embed_chart_with_caption(
            doc,
            after_element=sec61_para._p,
            image_path=CHART_MODEL_COMP_F1,
            caption_text=FIG4_CAPTION_TEXT,
            width_in=5.85,
        )


def _apply_enhancement_c_and_citations(doc: docx.Document) -> None:
    """
    - Enhancement C: Add 1 concise sentence in Section 6.2 about Logistic
      Regression's top Negative feature (mocking "hahaha") vs. VADER scoring
      laughter/😂 as Positive.
    - Add in-text citation (Landis & Koch, 1977) in Section 5.1 for Fleiss' kappa.
    """
    for p in doc.paragraphs:
        txt = p.text
        if "Fleiss’ kappa was 0.8409" in txt or "Fleiss' kappa was 0.8409" in txt:
            if "Landis & Koch" not in txt:
                new_txt = txt.replace(
                    "indicating agreement beyond chance.",
                    "indicating almost perfect agreement beyond chance (Landis & Koch, 1977).",
                )
                p.text = ""
                r = p.add_run(new_txt)
                _set_run_font(r, name="Times New Roman")
        elif "Lexicons score text using predefined vocabularies and rules." in txt:
            if "hahaha" not in txt:
                anchor = "The supervised models learn from human-labeled comments in the study domain."
                if anchor in txt:
                    new_txt = txt.replace(anchor, f"{anchor} {HAHAHA_SENTENCE}")
                else:
                    new_txt = f"{txt.rstrip()} {HAHAHA_SENTENCE}"
                p.text = ""
                r = p.add_run(new_txt)
                _set_run_font(r, name="Times New Roman")


def _fix_references_and_project_evidence(doc: docx.Document) -> None:
    """
    Fix 5:
      - Add Landis & Koch (1977) if missing.
      - Alphabetize all Reference paragraphs strictly A-Z by reordering XML
        <w:p> nodes (preserving Loria's clickable TextBlob hyperlink!).
      - Format References with APA hanging indent (0.5 in) and LEFT alignment.
      - Include clickable GitHub repository URL in Project Evidence.
    """
    body = doc.element.body
    children = list(body)

    ref_hdr_idx = None
    proj_ev_idx = None
    for idx, el in enumerate(children):
        if el.tag == qn("w:p"):
            t = _para_text(el).strip()
            if t == "REFERENCES":
                ref_hdr_idx = idx
            elif t == "Project Evidence":
                proj_ev_idx = idx

    if ref_hdr_idx is not None and proj_ev_idx is not None and proj_ev_idx > ref_hdr_idx:
        ref_els = [
            el
            for el in children[ref_hdr_idx + 1 : proj_ev_idx]
            if el.tag == qn("w:p") and _para_text(el).strip()
        ]

        # Add Landis & Koch (1977) if not already present
        if not any("Landis, J. R." in _para_text(el) for el in ref_els):
            lk_el = _insert_paragraph_after(children[ref_hdr_idx])
            lk_p = _wrap_paragraph(lk_el, doc._body)
            lk_p.style = doc.styles["normal"]
            r = lk_p.add_run(LANDIS_KOCH_TEXT)
            _set_run_font(r, name="Times New Roman")
            ref_els.append(lk_el)

        # Sort strictly A-Z by leading author/title text (case-insensitive)
        ref_els_sorted = sorted(
            ref_els,
            key=lambda el: _para_text(el).strip().lower(),
        )

        # Re-insert right after REFERENCES heading in strict A-Z order
        anchor = children[ref_hdr_idx]
        for el in ref_els_sorted:
            _remove_element(el)
            anchor.addnext(el)
            anchor = el

            p = _wrap_paragraph(el, doc._body)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Inches(0.5)
            p.paragraph_format.first_line_indent = Inches(-0.5)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(6)

    # Update Project Evidence paragraph with clickable GitHub repository URL
    for p in doc.paragraphs:
        if "Dataset counts and plots come from the team" in p.text:
            if REPO_URL in p.text:
                break
            p.text = ""
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = None
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(6)
            r1 = p.add_run(
                "Dataset counts and plots come from the team\u2019s Week 14 repository ("
            )
            _set_run_font(r1, name="Times New Roman")
            _add_hyperlink(p, REPO_URL, REPO_URL)
            r2 = p.add_run(
                "). The supporting files include preprocessing_summary.txt, "
                "lexicon_summary.txt and ml_results.txt. Human annotation agreement "
                "appears in inter_annotator_report.txt."
            )
            _set_run_font(r2, name="Times New Roman")
            break


def polish_report(input_path: Path, output_path: Path) -> None:
    doc = docx.Document(str(input_path))

    _fix_page1_school_year(doc)
    _fix_tables_inline_and_headers(doc)
    _remove_redundant_empty_paragraphs(doc)
    _format_headings_and_captions(doc)
    _add_table1_footnote(doc)
    _embed_enhancement_b_charts(doc)
    _apply_enhancement_c_and_citations(doc)
    _fix_references_and_project_evidence(doc)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"Saved polished report DOCX -> {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Polish and enhance the Group 5 CS412 Week 14 PIT Report DOCX."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_DOCX,
        help="Input report DOCX path.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_DOCX,
        help="Output polished DOCX path (defaults to in-place).",
    )
    args = parser.parse_args()
    polish_report(args.input, args.output)


if __name__ == "__main__":
    main()
