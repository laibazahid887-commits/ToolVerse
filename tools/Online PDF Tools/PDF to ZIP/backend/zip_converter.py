import os
import io
import zipfile
import pymupdf

def convert_pdf_to_zip(input_files, output_zip_path, mode='bundle'):
    """
    Convert uploaded PDF(s) to a compressed ZIP archive.
    
    Modes:
    - 'bundle': Packages all provided PDF files into a single ZIP archive with maximum deflate compression.
    - 'extract_pages': Extracts every page of the uploaded PDF(s) as an individual standalone PDF and packages them into the ZIP archive.
    """
    total_original_bytes = 0
    total_pages = 0
    archived_files_count = 0
    file_manifest = []

    with zipfile.ZipFile(output_zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
        if mode == 'extract_pages':
            # Extract each page as a standalone PDF
            for file_info in input_files:
                fpath = file_info['path']
                orig_name = file_info['name']
                base_name = os.path.splitext(orig_name)[0]
                total_original_bytes += os.path.getsize(fpath)

                doc = pymupdf.open(fpath)
                page_count = len(doc)
                total_pages += page_count

                pad_len = max(3, len(str(page_count)))

                for page_idx in range(page_count):
                    single_doc = pymupdf.open()
                    single_doc.insert_pdf(doc, from_page=page_idx, to_page=page_idx)
                    page_bytes = single_doc.write(garbage=4, deflate=True)
                    single_doc.close()

                    archive_entry_name = f"{base_name}_page_{(page_idx + 1):0{pad_len}d}.pdf"
                    zipf.writestr(archive_entry_name, page_bytes)
                    archived_files_count += 1
                    file_manifest.append({
                        'name': archive_entry_name,
                        'size_bytes': len(page_bytes)
                    })

                doc.close()

        else:
            # Bundle entire PDFs into the archive
            for file_info in input_files:
                fpath = file_info['path']
                orig_name = file_info['name']
                fsize = os.path.getsize(fpath)
                total_original_bytes += fsize

                try:
                    doc = pymupdf.open(fpath)
                    total_pages += len(doc)
                    doc.close()
                except Exception:
                    total_pages += 1

                zipf.write(fpath, arcname=orig_name)
                archived_files_count += 1
                file_manifest.append({
                    'name': orig_name,
                    'size_bytes': fsize
                })

    final_size_bytes = os.path.getsize(output_zip_path)
    saved_bytes = max(0, total_original_bytes - final_size_bytes)
    percent_saved = round((saved_bytes / total_original_bytes) * 100, 1) if total_original_bytes > 0 else 0

    return {
        'initial_size_bytes': total_original_bytes,
        'final_size_bytes': final_size_bytes,
        'saved_bytes': saved_bytes,
        'percent_saved': percent_saved,
        'mode': mode,
        'archived_files_count': archived_files_count,
        'total_pages': total_pages,
        'manifest': file_manifest[:20]  # First 20 items preview
    }
