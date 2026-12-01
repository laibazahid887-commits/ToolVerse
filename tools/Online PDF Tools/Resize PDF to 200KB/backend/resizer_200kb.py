import os
import io
import pymupdf
from PIL import Image

TARGET_BYTES = 200 * 1024  # 200 KB = 204,800 bytes

def resize_pdf_to_200kb(input_path, output_path):
    """
    Intelligent PDF resizing engine targeting 200KB (approx 204,800 bytes).
    Applies multi-pass adaptive stream and image dimension resizing:
    1. Stream deflation, structure cleaning, and garbage collection.
    2. Adaptive image downsampling, dimension rescaling, and JPEG recompression.
    3. Iterative quality steps until target <= 200KB is achieved or optimal floor is reached.
    """
    initial_size = os.path.getsize(input_path)
    
    # If the file is already under 200KB, optimize cleanly without aggressive degradation
    if initial_size <= TARGET_BYTES:
        doc = pymupdf.open(input_path)
        page_count = len(doc)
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
            'target_met': final_size <= TARGET_BYTES,
            'target_kb': 200,
            'message': 'File was already under 200KB and optimized for cleanliness.'
        }

    # Progressive resizing passes targeting <= 200KB
    passes = [
        # Pass 1: Crisp high fidelity optimization
        {'max_dim': 1800, 'quality': 82, 'grayscale': False},
        # Pass 2: Balanced optimization
        {'max_dim': 1350, 'quality': 70, 'grayscale': False},
        # Pass 3: Moderate compression & rescaling
        {'max_dim': 1000, 'quality': 55, 'grayscale': False},
        # Pass 4: Deeper compression with grayscale fallback if needed
        {'max_dim': 750, 'quality': 38, 'grayscale': True},
        # Pass 5: Maximum compression for heavy documents
        {'max_dim': 550, 'quality': 26, 'grayscale': True}
    ]

    best_output_bytes = None
    best_size = initial_size
    page_count = 1

    for pass_idx, settings in enumerate(passes):
        doc = pymupdf.open(input_path)
        page_count = len(doc)
        processed_xrefs = set()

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
                        if not image_bytes or len(image_bytes) < 2048:
                            continue

                        img = Image.open(io.BytesIO(image_bytes))
                        w, h = img.size
                        max_d = settings['max_dim']
                        scale = min(1.0, max_d / max(w, h))

                        new_w = max(1, int(w * scale))
                        new_h = max(1, int(h * scale))

                        if scale < 1.0:
                            img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

                        # Color handling
                        if settings['grayscale']:
                            img = img.convert('L')
                        else:
                            if img.mode in ('RGBA', 'LA', 'P'):
                                bg = Image.new('RGB', img.size, (255, 255, 255))
                                if img.mode == 'P':
                                    img = img.convert('RGBA')
                                bg.paste(img, mask=img.split()[-1] if 'A' in img.mode else None)
                                img = bg
                            elif img.mode != 'RGB':
                                img = img.convert('RGB')

                        out_buf = io.BytesIO()
                        img.save(out_buf, format='JPEG', quality=settings['quality'], optimize=True)
                        compressed_bytes = out_buf.getvalue()

                        if len(compressed_bytes) < len(image_bytes):
                            page.replace_image(xref, stream=compressed_bytes)
                    except Exception:
                        continue
            except Exception:
                continue

        # Save to memory buffer
        out_stream = io.BytesIO()
        doc.save(
            out_stream,
            garbage=4,
            deflate=True,
            clean=True
        )
        doc.close()

        curr_bytes = out_stream.getvalue()
        curr_size = len(curr_bytes)

        if best_output_bytes is None or curr_size < best_size:
            best_output_bytes = curr_bytes
            best_size = curr_size

        # If reached target <= 200KB, stop early and use this result!
        if curr_size <= TARGET_BYTES:
            break

    # Write best result to output file
    if best_output_bytes is not None:
        with open(output_path, 'wb') as f:
            f.write(best_output_bytes)
    else:
        # Fallback to standard save
        doc = pymupdf.open(input_path)
        doc.save(output_path, garbage=4, deflate=True, clean=True)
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
        'target_met': final_size <= TARGET_BYTES,
        'target_kb': 200,
        'message': 'PDF document successfully resized for 200KB target.' if final_size <= TARGET_BYTES else 'PDF resized to maximum compression possible.'
    }
