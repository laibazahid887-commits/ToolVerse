import os
import openpyxl
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def convert_excel_to_pdf(excel_path, pdf_path):
    """
    High-fidelity Excel to PDF converter.
    Parses workbook worksheets, cells, and headers to produce
    a crisp, standardized vector PDF document.
    """
    wb = openpyxl.load_workbook(excel_path, data_only=True)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'SheetTitle',
        parent=styles['Heading2'],
        fontSize=15,
        leading=18,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=10,
        fontName='Helvetica-Bold'
    )
    cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontSize=9,
        leading=11,
        textColor=colors.HexColor('#1E293B'),
        fontName='Helvetica'
    )
    header_cell_style = ParagraphStyle(
        'HeaderCell',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=12,
        textColor=colors.HexColor('#FFFFFF'),
        fontName='Helvetica-Bold'
    )
    
    sheet_count = 0
    
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        
        all_rows = list(ws.iter_rows(values_only=True))
        if not all_rows:
            continue
            
        non_empty_rows = [r for r in all_rows if any(cell is not None and str(cell).strip() != '' for cell in r)]
        if not non_empty_rows:
            continue
            
        sheet_count += 1
        max_cols = max(len([c for c in r if c is not None]) for r in non_empty_rows)
        if max_cols == 0:
            continue
            
        # Sheet Title
        elements.append(Paragraph(f"Worksheet: {sheet_name}", title_style))
        elements.append(Spacer(1, 4))
        
        table_data = []
        for row_idx, r in enumerate(non_empty_rows):
            formatted_row = []
            for col_idx in range(max_cols):
                val = r[col_idx] if col_idx < len(r) else ""
                val_str = "" if val is None else str(val)
                
                # Format numbers if numeric
                if isinstance(val, (int, float)):
                    if abs(val) >= 1000:
                        val_str = f"{val:,.2f}" if isinstance(val, float) else f"{val:,}"
                
                cur_style = header_cell_style if row_idx == 0 else cell_style
                formatted_row.append(Paragraph(val_str, cur_style))
            table_data.append(formatted_row)
            
        t = Table(table_data, repeatRows=1)
        t_style = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4F46E5')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ]
        
        # Alternating row highlights
        for r_idx in range(1, len(table_data)):
            if r_idx % 2 == 0:
                t_style.append(('BACKGROUND', (0, r_idx), (-1, r_idx), colors.HexColor('#F8FAFC')))
                
        t.setStyle(TableStyle(t_style))
        elements.append(t)
        elements.append(Spacer(1, 22))
        
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    doc.build(elements)
    
    return {
        'sheets_converted': max(1, sheet_count),
        'output_size_bytes': os.path.getsize(pdf_path)
    }
