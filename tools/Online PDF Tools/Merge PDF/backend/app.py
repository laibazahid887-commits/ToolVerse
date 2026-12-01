import os
import io
import re
import json
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from pypdf import PdfReader, PdfWriter

app = Flask(
    __name__,
    static_folder=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend")),
    static_url_path=""
)
CORS(app)

# Limit request size to 150 MB
app.config["MAX_CONTENT_LENGTH"] = 150 * 1024 * 1024


def parse_page_ranges(range_str: str, total_pages: int):
    """
    Parses a page range string like '1-3, 5, 7-9' into a list of 0-based page indices.
    If range_str is empty or '*', returns all 0-based page indices.
    """
    if not range_str or range_str.strip() in ("", "*", "all"):
        return list(range(total_pages))

    selected_pages = []
    parts = range_str.split(",")
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            sub = part.split("-")
            if len(sub) == 2:
                try:
                    start = int(sub[0].strip()) if sub[0].strip() else 1
                    end = int(sub[1].strip()) if sub[1].strip() else total_pages
                    start = max(1, min(start, total_pages))
                    end = max(1, min(end, total_pages))
                    if start <= end:
                        for p in range(start, end + 1):
                            if p - 1 not in selected_pages:
                                selected_pages.append(p - 1)
                    else:
                        for p in range(start, end - 1, -1):
                            if p - 1 not in selected_pages:
                                selected_pages.append(p - 1)
                except ValueError:
                    continue
        else:
            try:
                p = int(part)
                if 1 <= p <= total_pages and (p - 1) not in selected_pages:
                    selected_pages.append(p - 1)
            except ValueError:
                continue

    return selected_pages if selected_pages else list(range(total_pages))


@app.route("/")
def serve_index():
    """Serves the primary frontend interface."""
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
    return send_from_directory(frontend_dir, "index.html")


@app.route("/<path:path>")
def serve_static(path):
    """Serves static assets from frontend directory."""
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
    if os.path.exists(os.path.join(frontend_dir, path)):
        return send_from_directory(frontend_dir, path)
    return send_from_directory(frontend_dir, "index.html")


@app.route("/api/health", methods=["GET"])
def health_check():
    """Service health verification endpoint."""
    return jsonify({
        "status": "online",
        "service": "document_merger_service",
        "version": "1.0.0"
    })


@app.route("/api/inspect", methods=["POST"])
def inspect_documents():
    """Inspects uploaded PDF files and returns metadata and page counts."""
    if "files" not in request.files:
        return jsonify({"error": "No documents provided"}), 400

    uploaded_files = request.files.getlist("files")
    if not uploaded_files:
        return jsonify({"error": "File list is empty"}), 400

    results = []
    for file in uploaded_files:
        if not file.filename:
            continue
        try:
            content = file.read()
            reader = PdfReader(io.BytesIO(content))
            page_count = len(reader.pages)
            is_encrypted = reader.is_encrypted

            results.append({
                "filename": file.filename,
                "size_bytes": len(content),
                "page_count": page_count,
                "is_encrypted": is_encrypted
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "size_bytes": 0,
                "page_count": 0,
                "error": "Failed to read document"
            })

    return jsonify({"documents": results})


@app.route("/api/merge", methods=["POST"])
def merge_documents():
    """
    Merges multiple PDF files in specified order with optional page ranges and blank separators.
    """
    if "files" not in request.files:
        return jsonify({"error": "Please provide at least two PDF documents to merge."}), 400

    uploaded_files = request.files.getlist("files")
    if len(uploaded_files) < 2:
        return jsonify({"error": "At least two documents are required for merging."}), 400

    # Map files by their original filename or given index
    files_map = {}
    for idx, f in enumerate(uploaded_files):
        # Read content to memory buffer
        buf = io.BytesIO(f.read())
        key = f.filename or f"doc_{idx}"
        files_map[key] = buf
        files_map[str(idx)] = buf

    # Parse metadata if provided
    metadata_raw = request.form.get("metadata")
    metadata = {}
    if metadata_raw:
        try:
            metadata = json.loads(metadata_raw)
        except Exception:
            metadata = {}

    order = metadata.get("order", [])
    page_ranges = metadata.get("page_ranges", {})
    add_blank_page = metadata.get("add_blank_page", False)
    custom_filename = metadata.get("output_filename", "merged_document.pdf").strip()
    if not custom_filename.lower().endswith(".pdf"):
        custom_filename += ".pdf"
    # Sanitize output filename
    custom_filename = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', custom_filename)

    writer = PdfWriter()
    total_merged_pages = 0
    merged_docs_count = 0

    # Determine processing order
    if order:
        sequence = order
    else:
        sequence = [f.filename for f in uploaded_files]

    for item_idx, key in enumerate(sequence):
        # Look up buffer
        file_buffer = None
        if key in files_map:
            file_buffer = files_map[key]
        elif str(item_idx) in files_map:
            file_buffer = files_map[str(item_idx)]

        if not file_buffer:
            continue

        try:
            file_buffer.seek(0)
            reader = PdfReader(file_buffer)
            total_pages = len(reader.pages)

            if total_pages == 0:
                continue

            # Check if custom page range is specified
            range_rule = page_ranges.get(str(item_idx)) or page_ranges.get(key) or ""
            chosen_pages = parse_page_ranges(range_rule, total_pages)

            for page_index in chosen_pages:
                if 0 <= page_index < total_pages:
                    writer.add_page(reader.pages[page_index])
                    total_merged_pages += 1

            merged_docs_count += 1

            # Optionally add a blank page separator between documents (not after the final document)
            if add_blank_page and item_idx < len(sequence) - 1:
                writer.add_blank_page()
                total_merged_pages += 1

        except Exception as e:
            return jsonify({
                "error": f"Failed while processing '{key}': {str(e)}"
            }), 400

    if total_merged_pages == 0 or merged_docs_count < 2:
        return jsonify({
            "error": "No valid pages were merged. Please check your uploaded files and page ranges."
        }), 400

    output_stream = io.BytesIO()
    writer.write(output_stream)
    output_stream.seek(0)
    output_size = output_stream.getbuffer().nbytes

    response = send_file(
        output_stream,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=custom_filename
    )
    response.headers["X-Total-Pages"] = str(total_merged_pages)
    response.headers["X-Merged-Files"] = str(merged_docs_count)
    response.headers["X-Output-Bytes"] = str(output_size)
    response.headers["Access-Control-Expose-Headers"] = "X-Total-Pages, X-Merged-Files, X-Output-Bytes, Content-Disposition"

    return response


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    print(f"Starting Document Merger Service on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
