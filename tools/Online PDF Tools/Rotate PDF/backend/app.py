import os
import io
import re
import json
import base64
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from pypdf import PdfReader, PdfWriter

try:
    import pypdfium2 as pdfium
    HAS_PDFIUM = True
except ImportError:
    HAS_PDFIUM = False

app = Flask(
    __name__,
    static_folder=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend")),
    static_url_path=""
)
CORS(app)

# Support up to 150MB files
app.config["MAX_CONTENT_LENGTH"] = 150 * 1024 * 1024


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
        "service": "document_rotator_service",
        "version": "1.0.0"
    })


@app.route("/api/upload-and-render", methods=["POST"])
def upload_and_render():
    """
    Ingests an uploaded PDF document, extracts metadata, and renders
    high-fidelity thumbnail images for each page.
    """
    if "file" not in request.files:
        return jsonify({"error": "No PDF document provided"}), 400

    uploaded_file = request.files["file"]
    if not uploaded_file.filename:
        return jsonify({"error": "Invalid filename"}), 400

    try:
        content = uploaded_file.read()
        reader = PdfReader(io.BytesIO(content))
        page_count = len(reader.pages)

        if page_count == 0:
            return jsonify({"error": "The uploaded PDF has no pages"}), 400

        pages_data = []

        # Render page thumbnails with pdfium if available
        pdfium_doc = None
        if HAS_PDFIUM:
            try:
                pdfium_doc = pdfium.PdfDocument(content)
            except Exception:
                pdfium_doc = None

        for idx in range(page_count):
            thumb_data_url = None
            orig_rotation = 0

            try:
                page_obj = reader.pages[idx]
                orig_rotation = page_obj.get("/Rotate", 0)
                if isinstance(orig_rotation, int):
                    orig_rotation = orig_rotation % 360
                else:
                    orig_rotation = 0
            except Exception:
                orig_rotation = 0

            if pdfium_doc:
                try:
                    # Render page at 72-100 DPI for fast crisp thumbnail
                    p = pdfium_doc[idx]
                    image = p.render(scale=1.0).to_pil()
                    # Resize thumbnail to max 260px height for optimal payload
                    image.thumbnail((220, 280))
                    buffer = io.BytesIO()
                    image.save(buffer, format="JPEG", quality=80)
                    b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
                    thumb_data_url = f"data:image/jpeg;base64,{b64}"
                except Exception:
                    thumb_data_url = None

            pages_data.append({
                "page_index": idx,
                "page_number": idx + 1,
                "original_rotation": orig_rotation,
                "thumbnail_url": thumb_data_url
            })

        return jsonify({
            "filename": uploaded_file.filename,
            "size_bytes": len(content),
            "page_count": page_count,
            "pages": pages_data
        })

    except Exception as e:
        return jsonify({"error": f"Failed to process document: {str(e)}"}), 400


@app.route("/api/rotate", methods=["POST"])
def rotate_document():
    """
    Rotates specific pages or all pages of a PDF document according to angles
    provided in metadata and streams back the newly rotated PDF.
    """
    if "file" not in request.files:
        return jsonify({"error": "No PDF document provided"}), 400

    uploaded_file = request.files["file"]
    if not uploaded_file.filename:
        return jsonify({"error": "Invalid filename"}), 400

    metadata_raw = request.form.get("metadata", "{}")
    try:
        metadata = json.loads(metadata_raw)
    except Exception:
        metadata = {}

    page_rotations = metadata.get("page_rotations", {})
    global_rotation = metadata.get("global_rotation", 0)
    custom_filename = metadata.get("output_filename", "rotated_document.pdf").strip()
    if not custom_filename.lower().endswith(".pdf"):
        custom_filename += ".pdf"
    custom_filename = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', custom_filename)

    try:
        content = uploaded_file.read()
        reader = PdfReader(io.BytesIO(content))
        writer = PdfWriter()

        total_pages = len(reader.pages)
        if total_pages == 0:
            return jsonify({"error": "The document contains no pages"}), 400

        rotated_pages_count = 0

        for idx in range(total_pages):
            page = reader.pages[idx]
            # Check for page-specific rotation or global rotation
            angle = page_rotations.get(str(idx), global_rotation)
            try:
                angle = int(angle) % 360
            except (ValueError, TypeError):
                angle = 0

            if angle != 0:
                page.rotate(angle)
                rotated_pages_count += 1

            writer.add_page(page)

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
        response.headers["X-Total-Pages"] = str(total_pages)
        response.headers["X-Rotated-Pages"] = str(rotated_pages_count)
        response.headers["X-Output-Bytes"] = str(output_size)
        response.headers["Access-Control-Expose-Headers"] = "X-Total-Pages, X-Rotated-Pages, X-Output-Bytes, Content-Disposition"

        return response

    except Exception as e:
        return jsonify({"error": f"Failed while rotating document: {str(e)}"}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5002))
    print(f"Starting Document Rotator Service on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
