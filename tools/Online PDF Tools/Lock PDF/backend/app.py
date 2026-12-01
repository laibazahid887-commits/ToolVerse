import os
import io
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import pypdf

# Initialize Flask application
app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend'))
CORS(app)

PORT = 5004

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health status check endpoint."""
    return jsonify({
        "status": "online",
        "service": "document_encryption_service",
        "version": "1.0.0"
    })

@app.route('/api/inspect', methods=['POST'])
def inspect_document():
    """Inspects an uploaded document to verify lock status and page metrics."""
    if 'file' not in request.files:
        return jsonify({"error": "No document file was attached."}), 400

    uploaded_file = request.files['file']
    if not uploaded_file.filename:
        return jsonify({"error": "No selected file."}), 400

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
            "error": "Failed to inspect document. Please ensure the file is a valid PDF.",
            "details": str(e)
        }), 400

@app.route('/api/lock', methods=['POST'])
def lock_document():
    """Encrypts document with standard cipher and access permissions."""
    if 'file' not in request.files:
        return jsonify({"error": "No document file attached."}), 400

    uploaded_file = request.files['file']
    password = request.form.get('password', '').strip()
    owner_password = request.form.get('owner_password', '').strip() or password
    algorithm = request.form.get('algorithm', 'AES-256').strip()
    allow_printing = request.form.get('allow_printing', 'true').lower() == 'true'
    allow_copying = request.form.get('allow_copying', 'true').lower() == 'true'
    allow_modifying = request.form.get('allow_modifying', 'false').lower() == 'true'

    if not password:
        return jsonify({"error": "A security password is required to protect this document."}), 400

    try:
        file_bytes = uploaded_file.read()
        stream = io.BytesIO(file_bytes)
        reader = pypdf.PdfReader(stream)

        if reader.is_encrypted:
            return jsonify({
                "error": "This document is already password-protected. Please unlock it before applying new protection."
            }), 400

        # Build access permissions
        permissions = pypdf.constants.UserAccessPermissions(0)
        if allow_printing:
            permissions |= (pypdf.constants.UserAccessPermissions.PRINT |
                            pypdf.constants.UserAccessPermissions.PRINT_TO_REPRESENTATION)
        if allow_copying:
            permissions |= (pypdf.constants.UserAccessPermissions.EXTRACT |
                            pypdf.constants.UserAccessPermissions.EXTRACT_TEXT_AND_GRAPHICS)
        if allow_modifying:
            permissions |= (pypdf.constants.UserAccessPermissions.MODIFY |
                            pypdf.constants.UserAccessPermissions.ADD_OR_MODIFY |
                            pypdf.constants.UserAccessPermissions.ASSEMBLE_DOC)

        writer = pypdf.PdfWriter()
        for page in reader.pages:
            writer.add_page(page)

        # Apply robust encryption algorithm
        cipher_algo = 'AES-256' if algorithm == 'AES-256' else 'AES-128'
        writer.encrypt(
            user_password=password,
            owner_password=owner_password,
            permissions_flag=permissions,
            algorithm=cipher_algo
        )

        output_stream = io.BytesIO()
        writer.write(output_stream)
        output_stream.seek(0)

        original_name = uploaded_file.filename or 'document.pdf'
        base_name, _ = os.path.splitext(original_name)
        safe_output_name = f"{base_name}_protected.pdf"

        return send_file(
            output_stream,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=safe_output_name
        )
    except Exception as e:
        return jsonify({
            "error": "Failed to encrypt document.",
            "details": str(e)
        }), 500

# Static File Delivery
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    """Serves client UI assets without external server requirements."""
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
    if path and os.path.exists(os.path.join(frontend_dir, path)):
        return send_from_directory(frontend_dir, path)
    return send_from_directory(frontend_dir, 'index.html')

if __name__ == '__main__':
    print(f"Starting Lock PDF Server on http://127.0.0.1:{PORT}")
    app.run(host='127.0.0.1', port=PORT, debug=False)
