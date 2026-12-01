import os
import io
import tempfile
import uuid
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import pypdf
from pdf2docx import Converter

# Initialize Flask application
app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend'))
CORS(app)

PORT = 5005

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint for the converter service."""
    return jsonify({
        "status": "online",
        "service": "document_converter_service",
        "version": "1.0.0"
    })

@app.route('/api/inspect', methods=['POST'])
def inspect_document():
    """Pre-inspects document to retrieve page count and encryption status."""
    if 'file' not in request.files:
        return jsonify({"error": "No file was attached."}), 400

    uploaded_file = request.files['file']
    if not uploaded_file.filename:
        return jsonify({"error": "No file selected."}), 400

    try:
        file_bytes = uploaded_file.read()
        file_size = len(file_bytes)
        stream = io.BytesIO(file_bytes)
        reader = pypdf.PdfReader(stream)

        is_encrypted = reader.is_encrypted
        page_count = 0
        if not is_encrypted:
            page_count = len(reader.pages)

        return jsonify({
            "is_encrypted": is_encrypted,
            "page_count": page_count,
            "file_name": uploaded_file.filename,
            "file_size": file_size
        })
    except Exception as e:
        return jsonify({
            "error": "Failed to read document. Please ensure the file is a valid PDF.",
            "details": str(e)
        }), 400

@app.route('/api/convert', methods=['POST'])
def convert_to_word():
    """Converts uploaded PDF document to editable Word (.docx) document."""
    if 'file' not in request.files:
        return jsonify({"error": "No file attached."}), 400

    uploaded_file = request.files['file']
    if not uploaded_file.filename:
        return jsonify({"error": "No file selected."}), 400

    custom_name = request.form.get('output_filename', '').strip()

    temp_dir = tempfile.gettempdir()
    unique_id = str(uuid.uuid4())
    temp_pdf_path = os.path.join(temp_dir, f"input_{unique_id}.pdf")
    temp_docx_path = os.path.join(temp_dir, f"output_{unique_id}.docx")

    try:
        # Save input stream to temp path for conversion
        file_bytes = uploaded_file.read()
        with open(temp_pdf_path, 'wb') as f:
            f.write(file_bytes)

        # Quick check for password encryption
        reader = pypdf.PdfReader(temp_pdf_path)
        if reader.is_encrypted:
            return jsonify({
                "error": "This document is password-protected. Please unlock it before converting."
            }), 400

        # Execute high-fidelity conversion
        cv = Converter(temp_pdf_path)
        cv.convert(temp_docx_path, start=0, end=None)
        cv.close()

        if not os.path.exists(temp_docx_path):
            return jsonify({"error": "Conversion failed to generate output document."}), 500

        with open(temp_docx_path, 'rb') as f:
            docx_bytes = f.read()

        output_stream = io.BytesIO(docx_bytes)
        output_stream.seek(0)

        # Prepare safe download name
        if custom_name:
            download_name = custom_name if custom_name.endswith('.docx') else f"{custom_name}.docx"
        else:
            base_name, _ = os.path.splitext(uploaded_file.filename or 'document')
            download_name = f"{base_name}.docx"

        return send_file(
            output_stream,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            as_attachment=True,
            download_name=download_name
        )

    except Exception as e:
        return jsonify({
            "error": "Failed to convert document.",
            "details": str(e)
        }), 500

    finally:
        # Immediate cleanup of temporary files to guarantee zero disk retention
        for path in [temp_pdf_path, temp_docx_path]:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception:
                    pass

# Static File Delivery
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    """Serves frontend static UI assets without external server dependencies."""
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
    if path and os.path.exists(os.path.join(frontend_dir, path)):
        return send_from_directory(frontend_dir, path)
    return send_from_directory(frontend_dir, 'index.html')

if __name__ == '__main__':
    print(f"Starting PDF To Word Server on http://127.0.0.1:{PORT}")
    app.run(host='127.0.0.1', port=PORT, debug=False)
