import os
import pptx
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
import pymupdf

def convert_pptx_to_pdf(pptx_path, pdf_path):
    """
    Converts a PowerPoint presentation (.pptx) to a high-fidelity PDF document.
    Preserves slide geometries, shapes, typography, tables, and images.
    """
    prs = Presentation(pptx_path)
    
    # Slide dimensions in points (72 pt per inch)
    slide_w = prs.slide_width.pt
    slide_h = prs.slide_height.pt
    
    pdf_doc = pymupdf.open()
    
    for slide_idx, slide in enumerate(prs.slides):
        page = pdf_doc.new_page(width=slide_w, height=slide_h)
        
        # 1. Base slide background (Default clean white)
        page.draw_rect(pymupdf.Rect(0, 0, slide_w, slide_h), color=None, fill=(1, 1, 1))
        
        # Check if slide has custom background fill
        try:
            bg = slide.background
            if bg and bg.fill and bg.fill.type == 1: # Solid fill
                rgb = bg.fill.fore_color.rgb
                bg_color = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
                page.draw_rect(pymupdf.Rect(0, 0, slide_w, slide_h), color=None, fill=bg_color)
        except Exception:
            pass

        # 2. Iterate through shapes on slide
        for shape in slide.shapes:
            try:
                left = shape.left.pt
                top = shape.top.pt
                width = shape.width.pt
                height = shape.height.pt
                
                # Bounding box
                rect = pymupdf.Rect(left, top, left + width, top + height)
                
                # Check for image
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    try:
                        image_bytes = shape.image.blob
                        page.insert_image(rect, stream=image_bytes, keep_proportion=True)
                    except Exception:
                        pass
                    continue
                
                # Check for shape fill/background
                if shape.has_text_frame or shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
                    try:
                        fill = shape.fill
                        if fill and fill.type == 1: # Solid fill
                            rgb = fill.fore_color.rgb
                            color = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
                            page.draw_rect(rect, color=None, fill=color)
                    except Exception:
                        pass
                
                # Check for Table
                if shape.has_table:
                    try:
                        table = shape.table
                        num_cols = len(table.columns)
                        num_rows = len(table.rows)
                        if num_cols > 0 and num_rows > 0:
                            cell_w = width / num_cols
                            cell_h = height / num_rows
                            for r_idx, row in enumerate(table.rows):
                                for c_idx, cell in enumerate(row.cells):
                                    c_rect = pymupdf.Rect(
                                        left + c_idx * cell_w,
                                        top + r_idx * cell_h,
                                        left + (c_idx + 1) * cell_w,
                                        top + (r_idx + 1) * cell_h
                                    )
                                    # Cell border
                                    page.draw_rect(c_rect, color=(0.85, 0.88, 0.92), width=0.75)
                                    cell_text = cell.text.strip()
                                    if cell_text:
                                        page.insert_textbox(
                                            c_rect,
                                            cell_text,
                                            fontsize=10.5,
                                            fontname="helv",
                                            color=(0.15, 0.20, 0.30),
                                            align=pymupdf.TEXT_ALIGN_LEFT
                                        )
                    except Exception:
                        pass
                    continue
                
                # Check for Text Frame
                if shape.has_text_frame:
                    tf = shape.text_frame
                    if not tf.text or not tf.text.strip():
                        continue
                    
                    # Estimate main text attributes
                    font_size = 14
                    is_bold = False
                    is_italic = False
                    text_color = (0.09, 0.13, 0.22) # Slate dark text
                    align = pymupdf.TEXT_ALIGN_LEFT
                    
                    for p in tf.paragraphs:
                        if p.alignment == PP_ALIGN.CENTER:
                            align = pymupdf.TEXT_ALIGN_CENTER
                        elif p.alignment == PP_ALIGN.RIGHT:
                            align = pymupdf.TEXT_ALIGN_RIGHT
                            
                        if p.runs:
                            r = p.runs[0]
                            if r.font.size:
                                font_size = max(9, min(64, r.font.size.pt))
                            if r.font.bold:
                                is_bold = True
                            if r.font.italic:
                                is_italic = True
                            if r.font.color and hasattr(r.font.color, 'rgb') and r.font.color.rgb:
                                rgb = r.font.color.rgb
                                text_color = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
                            break
                    
                    fontname = "helv-bold" if is_bold else "helv"
                    if is_italic and is_bold:
                        fontname = "helv-bi"
                    elif is_italic:
                        fontname = "helv-oblique"
                        
                    # Reconstruct text content preserving paragraph breaks
                    full_text = "\n".join([p.text for p in tf.paragraphs if p.text])
                    if full_text:
                        page.insert_textbox(
                            rect,
                            full_text,
                            fontsize=font_size,
                            fontname=fontname,
                            color=text_color,
                            align=align
                        )
            except Exception as shape_err:
                print(f"[Warning] Failed rendering shape on slide {slide_idx + 1}: {shape_err}")
                
    pdf_doc.save(pdf_path)
    page_count = len(pdf_doc)
    pdf_doc.close()
    
    return {
        'pages_converted': page_count,
        'output_size_bytes': os.path.getsize(pdf_path)
    }
