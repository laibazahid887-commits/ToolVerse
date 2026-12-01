import os
import uuid
import time
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from resizer_200kb import resize_pdf_to_200kb

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'frontend'))
UPLOAD_DIR = os.path.join(BASE_DIR, 'temp_uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'temp_outputs')

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)

PORT = 5016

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
        'service': 'Resize PDF to 200KB Optimization Engine',
        'port': PORT,
        'timestamp': int(time.time())
    })

@app.route('/api/resize', methods=['POST'])
@app.route('/api/compress', methods=['POST'])
def resize_pdf_endpoint():
    cleanup_old_files()

    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file provided in request.'}), 400

    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'success': False, 'error': 'Empty filename uploaded.'}), 400

    orig_name = file.filename
    if not orig_name.lower().endswith('.pdf'):
        return jsonify({'success': False, 'error': 'Only PDF documents (.pdf) are supported.'}), 400

    uid = str(uuid.uuid4())
    input_filename = f"upload_{uid}.pdf"
    output_filename = f"resized_200kb_{uid}.pdf"

    input_path = os.path.join(UPLOAD_DIR, input_filename)
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    try:
        file.save(input_path)
        result = resize_pdf_to_200kb(input_path, output_path)

        base_stem = os.path.splitext(orig_name)[0]
        download_name = f"{base_stem}_200kb.pdf"

        result['success'] = True
        result['file_id'] = output_filename
        result['download_name'] = download_name
        result['initial_size_formatted'] = format_bytes(result['initial_size_bytes'])
        result['final_size_formatted'] = format_bytes(result['final_size_bytes'])
        result['saved_formatted'] = format_bytes(result['saved_bytes'])

        return jsonify(result), 200

    except Exception as e:
        return jsonify({'success': False, 'error': f"Failed to resize PDF: {str(e)}"}), 500

    finally:
        if os.path.exists(input_path):
            try:
                os.remove(input_path)
            except Exception:
                pass

@app.route('/api/download/<file_id>', methods=['GET'])
def download_file(file_id):
    safe_name = os.path.basename(file_id)
    file_path = os.path.join(OUTPUT_DIR, safe_name)

    if not os.path.exists(file_path):
        return jsonify({'error': 'File not found or expired.'}), 404

    custom_name = request.args.get('filename', 'resized_200kb.pdf')
    return send_file(
        file_path,
        as_attachment=True,
        download_name=custom_name,
        mimetype='application/pdf'
    )

if __name__ == '__main__':
    print(f"Starting Resize PDF to 200KB Server on port {PORT}...")
    app.run(host='0.0.0.0', port=PORT, debug=False)
