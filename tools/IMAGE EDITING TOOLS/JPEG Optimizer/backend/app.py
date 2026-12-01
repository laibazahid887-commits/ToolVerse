import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.optimizer import process_jpeg_optimizer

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
        'service': 'JPEG Optimizer API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'Please select a JPEG image file.'})

        file = request.files['file']
        if not file.filename:
            return jsonify({'success': False, 'error': 'No image file selected.'})

        image_bytes = file.read()
        if not image_bytes:
            return jsonify({'success': False, 'error': 'Uploaded file is empty.'})

        options = {}
        options_raw = request.form.get('options')
        if options_raw:
            try:
                opts = json.loads(options_raw)
                if isinstance(opts, dict):
                    options.update(opts)
            except Exception:
                pass

        result = process_jpeg_optimizer(image_bytes, options)
        return jsonify(result)

    except Exception as e:
        print("JPEG Optimizer handled exception:", str(e))
        return jsonify({'success': False, 'error': 'Could not process JPEG image. Please ensure it is a valid JPEG photo.'})

@app.errorhandler(Exception)
def handle_global_exception(e):
    return jsonify({'success': False, 'error': 'An unexpected error occurred. Please try again.'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5030))
    print(f"JPEG Optimizer Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
