import os
import io
import re
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from pypdf import PdfReader, PdfWriter

app = Flask(
    __name__,
    static_folder=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend")),
    static_url_path=""
)
CORS(app)

# Support documents up to 150MB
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
        "service": "document_unlocker_service",
        "version": "1.0.0"
    })


@app.route("/api/check-lock", methods=["POST"])
def check_document_lock():
    """
    Inspects an uploaded PDF document and detects whether it is encrypted
    or password-protected.
    """
    if "file" not in request.files:
        return jsonify({"error": "No PDF document provided"}), 400

    uploaded_file = request.files["file"]
    if not uploaded_file.filename:
        return jsonify({"error": "Invalid filename"}), 400

    try:
        content = uploaded_file.read()
        reader = PdfReader(io.BytesIO(content))
        is_encrypted = bool(reader.is_encrypted)
        page_count = 0
        needs_password = is_encrypted

        if is_encrypted:
            # Check if it can be read with an empty password (e.g. owner restrictions only)
            try:
                res = reader.decrypt("")
                if res != 0:
                    needs_password = False
                    page_count = len(reader.pages)
            except Exception:
                needs_password = True
        else:
            page_count = len(reader.pages)

        return jsonify({
            "filename": uploaded_file.filename,
            "size_bytes": len(content),
            "is_encrypted": is_encrypted,
            "needs_password": needs_password,
            "page_count": page_count
        })

    except Exception as e:
        return jsonify({"error": f"Failed to analyze document: {str(e)}"}), 400


@app.route("/api/unlock", methods=["POST"])
def unlock_document():
    """
    Decrypts a password-protected PDF document, strips all encryption
    restrictions, and returns an unlocked PDF file.
    """
    if "file" not in request.files:
        return jsonify({"error": "No PDF document provided"}), 400

    uploaded_file = request.files["file"]
    if not uploaded_file.filename:
        return jsonify({"error": "Invalid filename"}), 400

    password = request.form.get("password", "")
    custom_filename = request.form.get("output_filename", "unlocked_document.pdf").strip()
    if not custom_filename.lower().endswith(".pdf"):
        custom_filename += ".pdf"
    custom_filename = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', custom_filename)

    try:
        content = uploaded_file.read()
        reader = PdfReader(io.BytesIO(content))

        if reader.is_encrypted:
            decrypted = False
            # First attempt with provided password
            if password:
                try:
                    res = reader.decrypt(password)
                    if res != 0:
                        decrypted = True
                except Exception:
                    decrypted = False

            # If not yet decrypted, attempt with empty password (owner security)
            if not decrypted:
                try:
                    res = reader.decrypt("")
                    if res != 0:
                        decrypted = True
                except Exception:
                    decrypted = False

            if not decrypted:
                return jsonify({
                    "error": "Incorrect password. Please verify the credentials and try again."
                }), 400

        total_pages = len(reader.pages)
        if total_pages == 0:
            return jsonify({"error": "Document contains no readable pages."}), 400

        writer = PdfWriter()
        for idx in range(total_pages):
            writer.add_page(reader.pages[idx])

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
        response.headers["X-Output-Bytes"] = str(output_size)
        response.headers["Access-Control-Expose-Headers"] = "X-Total-Pages, X-Output-Bytes, Content-Disposition"

        return response

    except Exception as e:
        return jsonify({"error": f"Failed while unlocking document: {str(e)}"}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5003))
    print(f"Starting Document Unlocker Service on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
