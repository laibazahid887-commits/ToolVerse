import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.converter import process_png_to_ico

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

@app.route('/health', methods=['GET'])
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'service': 'PNG to ICO Favicon Generator API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No image file provided'}), 400

        file = request.files['file']
        if not file.filename:
            return jsonify({'success': False, 'error': 'No image file selected'}), 400

        png_bytes = file.read()
        if not png_bytes:
            return jsonify({'success': False, 'error': 'Uploaded file is empty'}), 400

        sizes_raw = request.form.get('sizes')
        sizes = [16, 32, 48, 64, 128, 256]
        if sizes_raw:
            try:
                if isinstance(sizes_raw, str):
                    if sizes_raw.startswith('['):
                        sizes = json.loads(sizes_raw)
                    else:
                        sizes = [int(s.strip()) for s in sizes_raw.split(',') if s.strip()]
            except Exception:
                pass

        result = process_png_to_ico(png_bytes, {'sizes': sizes})
        return jsonify(result)

    except Exception as e:
        print("PNG to ICO Conversion error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'PNG to ICO conversion failed'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5002))
    print(f"PNG to ICO Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
