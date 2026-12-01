import os
import io
import re
import uuid
import base64
import zipfile
import pymupdf # PyMuPDF

def render_pdf_thumbnails(pdf_path, max_pages=150, max_dim=280):
    """
    Renders high-quality visual thumbnails for pages in the PDF document.
    Returns list of page details with base64 data URLs.
    """
    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)
    pages_data = []

    # Render pages (limit to max_pages to keep memory & bandwidth optimal)
    render_limit = min(total_pages, max_pages)

    for idx in range(render_limit):
        page = doc[idx]
        rect = page.rect
        # Calculate scale to keep max dimension ~280px
        scale = max_dim / max(rect.width, rect.height) if max(rect.width, rect.height) > 0 else 1.0
        scale = min(scale, 1.5) # Cap scale

        matrix = pymupdf.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        img_bytes = pix.tobytes("jpeg")
        b64_str = base64.b64encode(img_bytes).decode("utf-8")
        thumb_url = f"data:image/jpeg;base64,{b64_str}"

        pages_data.append({
            "page_index": idx,
            "page_number": idx + 1,
            "width": int(rect.width),
            "height": int(rect.height),
            "thumbnail_url": thumb_url
        })

    # If document has more pages than render limit, provide placeholder metadata
    if total_pages > render_limit:
        for idx in range(render_limit, total_pages):
            pages_data.append({
                "page_index": idx,
                "page_number": idx + 1,
                "width": 595,
                "height": 842,
                "thumbnail_url": None
            })

    doc.close()
    return {
        "total_pages": total_pages,
        "rendered_pages": len(pages_data),
        "pages": pages_data
    }


def parse_page_ranges(range_str, total_pages):
    """
    Parses range strings like '1-3, 5, 8-10' into a sorted list of 0-indexed page numbers.
    """
    if not range_str or not range_str.strip():
        return list(range(total_pages))

    selected = set()
    parts = range_str.split(',')

    for part in parts:
        clean_part = part.strip()
        if not clean_part:
            continue

        if '-' in clean_part:
            bounds = clean_part.split('-')
            if len(bounds) == 2 and bounds[0].strip().isdigit() and bounds[1].strip().isdigit():
                start = int(bounds[0].strip())
                end = int(bounds[1].strip())
                if start > end:
                    start, end = end, start
                for p in range(start, end + 1):
                    if 1 <= p <= total_pages:
                        selected.add(p - 1)
        elif clean_part.isdigit():
            p = int(clean_part)
            if 1 <= p <= total_pages:
                selected.add(p - 1)

    return sorted(list(selected))


def execute_split(input_path, output_dir, mode='custom_selection', selected_indices=None,
                  merge_into_single=False, chunk_size=2, original_filename='document.pdf'):
    """
    Executes the splitting operation according to requested mode.
    """
    os.makedirs(output_dir, exist_ok=True)
    src_doc = pymupdf.open(input_path)
    total_pages = len(src_doc)

    if total_pages == 0:
        src_doc.close()
        raise ValueError("The provided PDF has 0 pages.")

    base_name = os.path.splitext(original_filename)[0]
    # Clean base name of any unsafe chars
    clean_base = re.sub(r'[^\w\-_\.]', '_', base_name).strip() or "document"
    unique_id = str(uuid.uuid4())[:8]

    # --- MODE 1: Extract All Pages ---
    if mode == 'extract_all':
        zip_filename = f"{clean_base}_all_pages_{unique_id}.zip"
        zip_path = os.path.join(output_dir, zip_filename)

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zip_out:
            for idx in range(total_pages):
                single_doc = pymupdf.open()
                single_doc.insert_pdf(src_doc, from_page=idx, to_page=idx)
                page_bytes = single_doc.tobytes(deflate=True)
                single_doc.close()

                entry_name = f"{clean_base}_page_{idx + 1}.pdf"
                zip_out.writestr(entry_name, page_bytes)

        src_doc.close()
        file_size = os.path.getsize(zip_path)
        return {
            "result_type": "zip",
            "file_id": zip_filename,
            "download_filename": f"{clean_base}_all_pages.zip",
            "pages_processed": total_pages,
            "items_count": total_pages,
            "output_size_bytes": file_size
        }

    # --- MODE 2: Custom Selection / Range ---
    elif mode == 'custom_selection':
        if not selected_indices:
            selected_indices = list(range(total_pages))

        # Filter valid indices
        valid_indices = [idx for idx in selected_indices if 0 <= idx < total_pages]
        if not valid_indices:
            src_doc.close()
            raise ValueError("No valid pages were selected for extraction.")

        if merge_into_single:
            # Merge selected pages into 1 single PDF
            pdf_filename = f"{clean_base}_extracted_{unique_id}.pdf"
            pdf_path = os.path.join(output_dir, pdf_filename)

            merged_doc = pymupdf.open()
            for idx in valid_indices:
                merged_doc.insert_pdf(src_doc, from_page=idx, to_page=idx)

            merged_doc.save(pdf_path, deflate=True)
            merged_doc.close()
            src_doc.close()

            file_size = os.path.getsize(pdf_path)
            return {
                "result_type": "pdf",
                "file_id": pdf_filename,
                "download_filename": f"{clean_base}_extracted.pdf",
                "pages_processed": len(valid_indices),
                "items_count": 1,
                "output_size_bytes": file_size
            }
        else:
            # Extract each selected page as an individual PDF inside a ZIP
            zip_filename = f"{clean_base}_selected_pages_{unique_id}.zip"
            zip_path = os.path.join(output_dir, zip_filename)

            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zip_out:
                for idx in valid_indices:
                    single_doc = pymupdf.open()
                    single_doc.insert_pdf(src_doc, from_page=idx, to_page=idx)
                    page_bytes = single_doc.tobytes(deflate=True)
                    single_doc.close()

                    entry_name = f"{clean_base}_page_{idx + 1}.pdf"
                    zip_out.writestr(entry_name, page_bytes)

            src_doc.close()
            file_size = os.path.getsize(zip_path)
            return {
                "result_type": "zip",
                "file_id": zip_filename,
                "download_filename": f"{clean_base}_selected_pages.zip",
                "pages_processed": len(valid_indices),
                "items_count": len(valid_indices),
                "output_size_bytes": file_size
            }

    # --- MODE 3: Split into chunks of N pages ---
    elif mode == 'split_chunks':
        chunk_size = max(1, int(chunk_size))
        zip_filename = f"{clean_base}_chunks_{unique_id}.zip"
        zip_path = os.path.join(output_dir, zip_filename)

        chunks_created = 0
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zip_out:
            for start_idx in range(0, total_pages, chunk_size):
                end_idx = min(start_idx + chunk_size - 1, total_pages - 1)
                chunk_doc = pymupdf.open()
                chunk_doc.insert_pdf(src_doc, from_page=start_idx, to_page=end_idx)
                chunk_bytes = chunk_doc.tobytes(deflate=True)
                chunk_doc.close()

                entry_name = f"{clean_base}_pages_{start_idx + 1}-{end_idx + 1}.pdf"
                zip_out.writestr(entry_name, chunk_bytes)
                chunks_created += 1

        src_doc.close()
        file_size = os.path.getsize(zip_path)
        return {
            "result_type": "zip",
            "file_id": zip_filename,
            "download_filename": f"{clean_base}_split_chunks.zip",
            "pages_processed": total_pages,
            "items_count": chunks_created,
            "output_size_bytes": file_size
        }

    else:
        src_doc.close()
        raise ValueError(f"Unknown split mode: {mode}")
