import os
import zipfile
import pymupdf

def convert_pdf_to_jpg(pdf_path, output_dir, file_id, dpi=150, quality=95):
    """
    Converts each page of a PDF document into high-resolution JPG images.
    If multiple pages, also builds a ZIP archive for one-click downloading.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"Source PDF not found: {pdf_path}")
        
    os.makedirs(output_dir, exist_ok=True)
    
    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)
    if total_pages == 0:
        doc.close()
        raise ValueError("The provided PDF contains no pages.")
        
    page_images = []
    total_output_bytes = 0
    
    # Render matrix for crisp rasterization
    zoom = dpi / 72.0
    matrix = pymupdf.Matrix(zoom, zoom)
    
    for i in range(total_pages):
        page = doc[i]
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        
        page_filename = f"{file_id}_page_{i + 1}.jpg"
        page_path = os.path.join(output_dir, page_filename)
        
        # Save high quality JPEG
        pix.save(page_path, "jpeg")
        
        file_size = os.path.getsize(page_path)
        total_output_bytes += file_size
        
        page_images.append({
            'page_number': i + 1,
            'filename': page_filename,
            'width': pix.width,
            'height': pix.height,
            'size_bytes': file_size
        })
        
    doc.close()
    
    # Always generate zip archive for the main download package
    zip_filename = f"{file_id}_images.zip"
    zip_path = os.path.join(output_dir, zip_filename)
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for p in page_images:
            src_path = os.path.join(output_dir, p['filename'])
            arc_name = f"page_{p['page_number']}.jpg"
            zipf.write(src_path, arc_name)
            
    zip_size_bytes = os.path.getsize(zip_path)

    return {
        'total_pages': total_pages,
        'page_images': page_images,
        'zip_filename': zip_filename,
        'is_multi_page': total_pages > 1,
        'total_size_bytes': zip_size_bytes
    }
