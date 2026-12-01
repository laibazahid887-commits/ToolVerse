import os
import sys
import uuid
import time
import json
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from splitter import render_pdf_thumbnails, parse_page_ranges, execute_split

FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')
UPLOAD_DIR = os.path.join(BASE_DIR, 'temp_uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'temp_outputs')

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)

# Support up to 100MB documents
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024

def format_size(bytes_num):
    if bytes_num < 1024:
        return f"{bytes_num} B"
    elif bytes_num < 1024 * 1024:
        return f"{bytes_num / 1024:.1f} KB"
    else:
        return f"{bytes_num / (1024 * 1024):.2f} MB"

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(FRONTEND_DIR, path)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'Split PDF Processing Engine',
        'port': 5011,
        'timestamp': int(time.time())
    })

@app.route('/api/upload-and-render', methods=['POST'])
def handle_upload_and_render():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No document provided.'}), 400

        uploaded_file = request.files['file']
        original_name = uploaded_file.filename or 'document.pdf'

        if not original_name.lower().endswith('.pdf'):
            return jsonify({'success': False, 'error': 'Please select a valid PDF file.'}), 400

        file_token = str(uuid.uuid4())
        saved_filename = f"{file_token}_{original_name}"
        input_path = os.path.join(UPLOAD_DIR, saved_filename)
        uploaded_file.save(input_path)

        # Render page previews
        render_info = render_pdf_thumbnails(input_path)

        return jsonify({
            'success': True,
            'file_token': file_token,
            'original_filename': original_name,
            'file_size_bytes': os.path.getsize(input_path),
            'file_size_formatted': format_size(os.path.getsize(input_path)),
            'total_pages': render_info['total_pages'],
            'pages': render_info['pages']
        })

    except Exception as e:
        return jsonify({'success': False, 'error': f'Failed to process PDF: {str(e)}'}), 500

@app.route('/api/split', methods=['POST'])
def handle_split():
    try:
        file_token = request.form.get('file_token')
        mode = request.form.get('mode', 'custom_selection')
        merge_into_single = request.form.get('merge_into_single', 'false').lower() == 'true'
        chunk_size = int(request.form.get('chunk_size', 2))
        selected_pages_raw = request.form.get('selected_pages', '')
        original_filename = request.form.get('original_filename', 'document.pdf')

        input_path = None

        # Look up saved token first
        if file_token:
            for f in os.listdir(UPLOAD_DIR):
                if f.startswith(file_token):
                    input_path = os.path.join(UPLOAD_DIR, f)
                    break

        # Or file directly passed in request
        if not input_path and 'file' in request.files:
            uploaded_file = request.files['file']
            file_token = str(uuid.uuid4())
            original_filename = uploaded_file.filename or original_filename
            input_path = os.path.join(UPLOAD_DIR, f"{file_token}_{original_filename}")
            uploaded_file.save(input_path)

        if not input_path or not os.path.exists(input_path):
            return jsonify({'success': False, 'error': 'Document session expired or not found. Please re-upload your PDF.'}), 400

        # Parse selected pages
        selected_indices = []
        if selected_pages_raw:
            try:
                # Can be a JSON list like [0, 1, 3] or range string "1-3, 5"
                if selected_pages_raw.strip().startswith('['):
                    selected_indices = json.loads(selected_pages_raw)
                else:
                    import pymupdf
                    doc_temp = pymupdf.open(input_path)
                    total_p = len(doc_temp)
                    doc_temp.close()
                    selected_indices = parse_page_ranges(selected_pages_raw, total_p)
            except Exception:
                selected_indices = []

        # Execute split
        result = execute_split(
            input_path=input_path,
            output_dir=OUTPUT_DIR,
            mode=mode,
            selected_indices=selected_indices,
            merge_into_single=merge_into_single,
            chunk_size=chunk_size,
            original_filename=original_filename
        )

        return jsonify({
            'success': True,
            'file_id': result['file_id'],
            'download_filename': result['download_filename'],
            'result_type': result['result_type'],
            'pages_processed': result['pages_processed'],
            'items_count': result['items_count'],
            'output_size_bytes': result['output_size_bytes'],
            'output_size_formatted': format_size(result['output_size_bytes']),
            'message': 'PDF split successfully!'
        })

    except Exception as e:
        return jsonify({'success': False, 'error': f'Splitting failed: {str(e)}'}), 500

@app.route('/api/download/<file_id>', methods=['GET'])
def download_result(file_id):
    try:
        safe_id = os.path.basename(file_id)
        file_path = os.path.join(OUTPUT_DIR, safe_id)

        if not os.path.exists(file_path):
            return jsonify({'error': 'Split file not found or expired.'}), 404

        download_name = request.args.get('filename', safe_id)
        if safe_id.endswith('.zip'):
            mimetype = 'application/zip'
        else:
            mimetype = 'application/pdf'

        return send_file(
            file_path,
            as_attachment=True,
            download_name=download_name,
            mimetype=mimetype
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5011))
    print(f"Starting Split PDF Server on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=False)
