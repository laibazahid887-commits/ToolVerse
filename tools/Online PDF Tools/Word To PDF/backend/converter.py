import io
import os
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak, HRFlowable
)
import pypdf

def convert_docx_to_pdf(docx_path, pdf_path, page_size_name='letter'):
    """
    Converts a Word (.docx) document into a high-fidelity PDF file
    preserving headings, bold/italic runs, colors, bullet points, tables, and spacing.
    """
    page_size = A4 if str(page_size_name).lower() == 'a4' else letter
    
    doc = Document(docx_path)
    
    # Target PDF document setup with 0.75 in (54 pt) margins
    pdf = SimpleDocTemplate(
        pdf_path,
        pagesize=page_size,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    normal_style = styles['Normal']
    normal_style.fontSize = 10.5
    normal_style.leading = 15
    normal_style.textColor = colors.HexColor('#1E293B')
    
    story = []
    
    align_map = {
        WD_ALIGN_PARAGRAPH.LEFT: 0,
        WD_ALIGN_PARAGRAPH.CENTER: 1,
        WD_ALIGN_PARAGRAPH.RIGHT: 2,
        WD_ALIGN_PARAGRAPH.JUSTIFY: 4
    }
    
    # Iterate through body elements to maintain document structure and order
    for element in doc.element.body:
        # Paragraphs
        if element.tag.endswith('p'):
            p = None
            for cand in doc.paragraphs:
                if cand._p == element:
                    p = cand
                    break
            if not p:
                continue
                
            raw_text = p.text.strip()
            if not raw_text:
                story.append(Spacer(1, 6))
                continue
                
            # Parse runs with formatting
            p_xml = ""
            for run in p.runs:
                r_text = run.text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                if not r_text:
                    continue
                open_tags = ""
                close_tags = ""
                if run.bold:
                    open_tags += "<b>"
                    close_tags = "</b>" + close_tags
                if run.italic:
                    open_tags += "<i>"
                    close_tags = "</i>" + close_tags
                if run.underline:
                    open_tags += "<u>"
                    close_tags = "</u>" + close_tags
                if run.font.color and run.font.color.rgb:
                    color_hex = f"#{run.font.color.rgb}"
                    open_tags += f'<font color="{color_hex}">'
                    close_tags = "</font>" + close_tags
                if run.font.size:
                    size_pt = max(8, min(run.font.size.pt, 28))
                    open_tags += f'<font size="{size_pt}">'
                    close_tags = "</font>" + close_tags
                    
                p_xml += f"{open_tags}{r_text}{close_tags}"
                
            if not p_xml:
                continue
                
            align = align_map.get(p.alignment, 0)
            style_name = str(p.style.name) if p.style else 'Normal'
            
            p_style = ParagraphStyle(
                f'DocxPara_{len(story)}',
                parent=normal_style,
                alignment=align,
                spaceAfter=5
            )
            
            if 'Heading 1' in style_name or 'Title' in style_name:
                p_style.fontSize = 20
                p_style.leading = 24
                p_style.textColor = colors.HexColor('#0F172A')
                p_style.spaceBefore = 12
                p_style.spaceAfter = 8
            elif 'Heading 2' in style_name:
                p_style.fontSize = 15
                p_style.leading = 19
                p_style.textColor = colors.HexColor('#1E293B')
                p_style.spaceBefore = 10
                p_style.spaceAfter = 6
            elif 'Heading 3' in style_name:
                p_style.fontSize = 12.5
                p_style.leading = 16
                p_style.textColor = colors.HexColor('#334155')
                p_style.spaceBefore = 8
                p_style.spaceAfter = 4
            elif 'List' in style_name or 'Bullet' in style_name:
                p_style.leftIndent = 16
                p_style.firstLineIndent = -10
                p_xml = f"&bull; {p_xml}"
                
            try:
                story.append(Paragraph(p_xml, p_style))
            except Exception:
                safe_text = raw_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                story.append(Paragraph(safe_text, p_style))
                
        # Tables
        elif element.tag.endswith('tbl'):
            table_obj = None
            for cand in doc.tables:
                if cand._tbl == element:
                    table_obj = cand
                    break
            if not table_obj:
                continue
                
            table_data = []
            max_cols = 0
            for row in table_obj.rows:
                row_data = []
                for cell in row.cells:
                    cell_text = cell.text.strip().replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    cell_p = Paragraph(cell_text, normal_style)
                    row_data.append(cell_p)
                max_cols = max(max_cols, len(row_data))
                table_data.append(row_data)
                
            if table_data and max_cols > 0:
                available_width = page_size[0] - 108
                col_width = available_width / max_cols
                col_widths = [col_width] * max_cols
                
                rl_table = Table(table_data, colWidths=col_widths)
                rl_table.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#F8FAFC')),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0F172A')),
                    ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0,0), (-1,-1), 9.5),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                    ('TOPPADDING', (0,0), (-1,-1), 6),
                    ('LEFTPADDING', (0,0), (-1,-1), 7),
                    ('RIGHTPADDING', (0,0), (-1,-1), 7),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
                ]))
                story.append(Spacer(1, 4))
                story.append(rl_table)
                story.append(Spacer(1, 8))
                
    if not story:
        story.append(Paragraph("Converted Document", normal_style))
        
    pdf.build(story)
    
    # Get page count
    total_pages = 1
    try:
        reader = pypdf.PdfReader(pdf_path)
        total_pages = len(reader.pages)
    except Exception:
        total_pages = 1
        
    return {
        'pages_converted': total_pages,
        'output_size_bytes': os.path.getsize(pdf_path)
    }
