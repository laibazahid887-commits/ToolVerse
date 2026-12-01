import os
import uuid
import time
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from zip_converter import convert_pdf_to_zip

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'frontend'))
UPLOAD_DIR = os.path.join(BASE_DIR, 'temp_uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'temp_outputs')

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)

PORT = 5021

def cleanup_old_files():
    now = time.time()
    for folder in [UPLOAD_DIR, OUTPUT_DIR]:
        for fname in os.listdir(folder):
            fpath = os.path.join(folder, fname)
            try:
                if os.path.isfile(fpath) and (now - os.path.getmtime(fpath)) > 3600:
                    os.remove(fpath)
            except Exception:
                pass

def format_bytes(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"

@app.route('/')
def serve_index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(FRONTEND_DIR, path)

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'PDF to ZIP Conversion Engine',
        'port': PORT,
        'timestamp': int(time.time())
    })

@app.route('/api/convert', methods=['POST'])
def convert_to_zip_endpoint():
    cleanup_old_files()

    uploaded_files = request.files.getlist('files')
    if not uploaded_files or len(uploaded_files) == 0:
        if 'file' in request.files:
            uploaded_files = [request.files['file']]
        else:
            return jsonify({'success': False, 'error': 'No files provided for conversion.'}), 400

    mode = request.form.get('mode', 'bundle')
    if mode not in ['bundle', 'extract_pages']:
        mode = 'bundle'

    session_id = str(uuid.uuid4())
    saved_inputs = []

    try:
        for f in uploaded_files:
            if not f or f.filename == '':
                continue
            if not f.filename.lower().endswith('.pdf'):
                continue
            
            clean_name = os.path.basename(f.filename)
            unique_name = f"{session_id}_{clean_name}"
            saved_path = os.path.join(UPLOAD_DIR, unique_name)
            f.save(saved_path)
            saved_inputs.append({
                'name': clean_name,
                'path': saved_path
            })

        if not saved_inputs:
            return jsonify({'success': False, 'error': 'No valid PDF files were uploaded.'}), 400

        output_zip_filename = f"archive_{session_id}.zip"
        output_zip_path = os.path.join(OUTPUT_DIR, output_zip_filename)

        result = convert_pdf_to_zip(saved_inputs, output_zip_path, mode=mode)

        if len(saved_inputs) == 1:
            base_name = os.path.splitext(saved_inputs[0]['name'])[0]
            if mode == 'extract_pages':
                download_name = f"{base_name}_pages.zip"
            else:
                download_name = f"{base_name}.zip"
        else:
            download_name = "pdf_collection.zip"

        result['success'] = True
        result['file_id'] = output_zip_filename
        result['download_name'] = download_name
        result['initial_size_formatted'] = format_bytes(result['initial_size_bytes'])
        result['final_size_formatted'] = format_bytes(result['final_size_bytes'])
        result['saved_formatted'] = format_bytes(result['saved_bytes'])

        return jsonify(result), 200

    except Exception as e:
        return jsonify({'success': False, 'error': f"Failed to create ZIP archive: {str(e)}"}), 500

    finally:
        for item in saved_inputs:
            p = item.get('path')
            if p and os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass

@app.route('/api/download/<file_id>', methods=['GET'])
def download_archive(file_id):
    safe_name = os.path.basename(file_id)
    file_path = os.path.join(OUTPUT_DIR, safe_name)

    if not os.path.exists(file_path):
        return jsonify({'error': 'Requested archive was not found or has expired.'}), 404

    download_name = request.args.get('filename', 'archive.zip')
    return send_file(
        file_path,
        as_attachment=True,
        download_name=download_name,
        mimetype='application/zip'
    )

if __name__ == '__main__':
    print(f"Starting PDF to ZIP Server on port {PORT}...")
    app.run(host='0.0.0.0', port=PORT, debug=False)
