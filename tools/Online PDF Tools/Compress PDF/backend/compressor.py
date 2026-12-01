import os
import io
import pymupdf
from PIL import Image

def compress_pdf(input_path, output_path, level='recommended'):
    """
    High-performance PDF compression engine.
    Optimizes embedded images, deflates streams, removes unused objects,
    and compacts PDF tables without altering layout structure.
    """
    initial_size = os.path.getsize(input_path)
    doc = pymupdf.open(input_path)
    page_count = len(doc)
    
    # Preset parameters for compression levels
    quality_presets = {
        'extreme': {'max_dim': 1000, 'quality': 50},
        'recommended': {'max_dim': 1600, 'quality': 70},
        'low': {'max_dim': 2400, 'quality': 85}
    }
    params = quality_presets.get(level, quality_presets['recommended'])
    
    processed_xrefs = set()
    
    # Process images on each page
    for page in doc:
        try:
            image_list = page.get_images(full=True)
            for img_info in image_list:
                xref = img_info[0]
                if xref in processed_xrefs:
                    continue
                processed_xrefs.add(xref)
                
                try:
                    base_image = doc.extract_image(xref)
                    if not base_image:
                        continue
                        
                    image_bytes = base_image.get("image")
                    if not image_bytes or len(image_bytes) < 4096: # Skip tiny icons/lines
                        continue
                        
                    img = Image.open(io.BytesIO(image_bytes))
                    w, h = img.size
                    max_d = params['max_dim']
                    scale = min(1.0, max_d / max(w, h))
                    
                    new_w = max(1, int(w * scale))
                    new_h = max(1, int(h * scale))
                    
                    if scale < 1.0:
                        img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
                        
                    # Normalize color mode for clean JPEG compression
                    if img.mode in ('RGBA', 'LA', 'P'):
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if 'A' in img.mode else None)
                        img = background
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')
                        
                    out_buf = io.BytesIO()
                    img.save(out_buf, format='JPEG', quality=params['quality'], optimize=True)
                    compressed_bytes = out_buf.getvalue()
                    
                    if len(compressed_bytes) < len(image_bytes):
                        page.replace_image(xref, stream=compressed_bytes)
                except Exception:
                    continue
        except Exception:
            continue
            
    # Save optimized PDF with maximal stream deflation
    doc.save(
        output_path,
        garbage=4,
        deflate=True,
        clean=True
    )
    doc.close()
    
    final_size = os.path.getsize(output_path)
    saved_bytes = max(0, initial_size - final_size)
    percent_saved = round((saved_bytes / initial_size) * 100, 1) if initial_size > 0 else 0
    
    return {
        'initial_size_bytes': initial_size,
        'final_size_bytes': final_size,
        'saved_bytes': saved_bytes,
        'percent_saved': percent_saved,
        'page_count': page_count,
        'level': level
    }
