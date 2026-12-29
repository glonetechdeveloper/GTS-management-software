"""Generate downloadable Word (.docx) documents using Glonetech's 2-page A4 letterhead.

- Uses full-page behind-text PNG anchors inside Word's first_page_header (Page 1: heading + footer)
  and repeating header (Pages 2+: footer only), so any number of pages automatically get the right background.
- Applies strict margins so body text NEVER overlaps the heading or footer.
- All text uses Times New Roman (or chosen font) at the selected font size (default 14pt).
"""
import io
import os
from pathlib import Path

from django.conf import settings
from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

A4_WIDTH_EMU = 7560310   # 8.27 in
A4_HEIGHT_EMU = 10692130  # 11.69 in


def _insert_fullpage_bg(header_or_footer, image_path, doc_pr_id):
    """Add a full-page A4 image anchored behind text at page origin (0, 0)."""
    p = header_or_footer.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    inline = run.add_picture(str(image_path), width=Inches(8.27), height=Inches(11.69))

    # Grab the relationship ID of the embedded picture
    blip = inline._inline.graphic.graphicData.pic.blipFill.blip
    r_id = blip.get(qn("r:embed"))

    # Replace inline drawing with behind-text floating anchor covering exact A4 page
    anchor_xml = f'''
    <wp:anchor xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
               xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
               xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"
               xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
               distT="0" distB="0" distL="0" distR="0"
               simplePos="0" relativeHeight="0" behindDoc="1"
               locked="1" layoutInCell="1" allowOverlap="1">
      <wp:simplePos x="0" y="0"/>
      <wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH>
      <wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV>
      <wp:extent cx="{A4_WIDTH_EMU}" cy="{A4_HEIGHT_EMU}"/>
      <wp:effectExtent l="0" t="0" r="0" b="0"/>
      <wp:wrapNone/>
      <wp:docPr id="{doc_pr_id}" name="LetterheadBg{doc_pr_id}"/>
      <wp:cNvGraphicFramePr/>
      <a:graphic>
        <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
          <pic:pic>
            <pic:nvPicPr>
              <pic:cNvPr id="{doc_pr_id}" name="LetterheadBg{doc_pr_id}.png"/>
              <pic:cNvPicPr/>
            </pic:nvPicPr>
            <pic:blipFill>
              <a:blip r:embed="{r_id}"/>
              <a:stretch><a:fillRect/></a:stretch>
            </pic:blipFill>
            <pic:spPr>
              <a:xfrm>
                <a:off x="0" y="0"/>
                <a:ext cx="{A4_WIDTH_EMU}" cy="{A4_HEIGHT_EMU}"/>
              </a:xfrm>
              <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
            </pic:spPr>
          </pic:pic>
        </a:graphicData>
      </a:graphic>
    </wp:anchor>
    '''
    drawing = run._r.find(qn("w:drawing"))
    if drawing is not None:
        for child in list(drawing):
            drawing.remove(child)
        drawing.append(parse_xml(anchor_xml))


def _resolve_letterhead_images():
    base = Path(settings.BASE_DIR) / "media" / "letterheads"
    p1 = base / "page1_bg.png"
    p2 = base / "page2_bg.png"
    if p1.exists() and p2.exists():
        return p1, p2
    # Fallback to assets folder
    assets = Path(settings.BASE_DIR).parent / "assets"
    a1 = assets / "letterhead-page1.png"
    a2 = assets / "letterhead-page2.png"
    if a1.exists() and a2.exists():
        return a1, a2
    return None, None


def _apply_font(run, font_name, font_size, bold=False, color=None):
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def _add_paragraph(doc, text, font_name, font_size, bold=False, space_after=6, space_before=0, color=(17, 19, 21)):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    run = p.add_run(text)
    _apply_font(run, font_name, font_size, bold=bold, color=color)
    return p


def build_proposal_docx_bytes(proposal, letterhead=None):
    font_name = proposal.font_family or "Times New Roman"
    font_size = int(proposal.font_size or 14)

    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.different_first_page_header_footer = True
    section.header_distance = Inches(0)
    section.footer_distance = Inches(0)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    p1_img, p2_img = _resolve_letterhead_images()
    if p1_img and p2_img:
        # Page 1: Heading + Footer full-page image
        _insert_fullpage_bg(section.first_page_header, p1_img, 101)
        # Page 2+: Footer-only full-page image (auto-repeats on every subsequent page)
        _insert_fullpage_bg(section.header, p2_img, 102)
        section.top_margin = Inches(2.25)
        section.bottom_margin = Inches(1.55)
    else:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(0.9)

    normal = doc.styles["Normal"]
    normal.font.name = font_name
    normal.font.size = Pt(font_size)

    doc_label = "SERVICE AGREEMENT / CONTRACT" if proposal.doc_type == "Contract" else "PROJECT PROPOSAL"
    _add_paragraph(doc, doc_label, font_name, max(11, font_size - 2), bold=True, space_after=4, color=(13, 92, 110))
    _add_paragraph(doc, proposal.title, font_name, font_size + 4, bold=True, space_after=10)

    meta_lines = [
        f"Reference No.: {proposal.code}",
        f"Prepared For: {proposal.client_name}" + (f" (Attn: {proposal.contact_person})" if proposal.contact_person else ""),
    ]
    if proposal.client_email:
        meta_lines.append(f"Client Email: {proposal.client_email}")
    if proposal.client_address:
        meta_lines.append(f"Address: {proposal.client_address}")
    if proposal.doc_type == "Contract" and proposal.contract_type:
        meta_lines.append(f"Contract Type: {proposal.contract_type}")
    meta_lines.append(f"Project Fee: {proposal.currency} {int(round(float(proposal.value or 0))):,}")
    if proposal.payment_terms:
        meta_lines.append(f"Payment Terms: {proposal.payment_terms}")
    if proposal.delivery_timeline:
        meta_lines.append(f"Delivery Timeline: {proposal.delivery_timeline}")
    if proposal.effective_date:
        meta_lines.append(f"Effective Date: {proposal.effective_date.strftime('%d %B %Y')}")
    if proposal.valid_until:
        meta_lines.append(f"Valid Until: {proposal.valid_until.strftime('%d %B %Y')}")

    for line in meta_lines:
        _add_paragraph(doc, line, font_name, font_size, space_after=2)

    if proposal.scope:
        _add_paragraph(doc, "Overview & Scope of Work", font_name, font_size + 1, bold=True, space_before=14, space_after=4)
        _add_paragraph(doc, proposal.scope, font_name, font_size, space_after=8)

    if proposal.deliverables:
        _add_paragraph(doc, "Deliverables", font_name, font_size + 1, bold=True, space_before=10, space_after=4)
        for line in proposal.deliverables.splitlines():
            clean = line.strip()
            if clean:
                _add_paragraph(doc, clean, font_name, font_size, space_after=3)

    enabled_clauses = [c for c in (proposal.clauses or []) if c.get("enabled", True)]
    if enabled_clauses:
        _add_paragraph(
            doc,
            "Terms & Clauses" if proposal.doc_type == "Contract" else "Key Terms",
            font_name,
            font_size + 2,
            bold=True,
            space_before=14,
            space_after=6,
        )
        for idx, clause in enumerate(enabled_clauses, start=1):
            title = str(clause.get("title") or "").strip()
            body = str(clause.get("body") or "").strip()
            _add_paragraph(doc, f"{idx}. {title}", font_name, font_size, bold=True, space_before=8, space_after=2)
            _add_paragraph(doc, body, font_name, font_size, space_after=6)

    if proposal.notes:
        _add_paragraph(doc, "Additional Notes", font_name, font_size, bold=True, space_before=10, space_after=3)
        _add_paragraph(doc, proposal.notes, font_name, font_size, space_after=8)

    _add_paragraph(doc, "Acceptance & Signatures", font_name, font_size + 1, bold=True, space_before=18, space_after=8)
    _add_paragraph(doc, "For Glonetech Solutions: ____________________________   Date: ______________", font_name, font_size, space_after=14)
    _add_paragraph(doc, f"For {proposal.client_name}: ____________________________   Date: ______________", font_name, font_size, space_after=6)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()
