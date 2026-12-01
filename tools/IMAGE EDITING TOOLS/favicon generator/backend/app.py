import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.converter import process_favicon_generator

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
        'service': 'Favicon Generator API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No image file provided'}), 400

        file = request.files['file']
        if not file.filename:
            return jsonify({'success': False, 'error': 'No image file selected'}), 400

        image_bytes = file.read()
        if not image_bytes:
            return jsonify({'success': False, 'error': 'Uploaded file is empty'}), 400

        options = {}
        options_raw = request.form.get('options')
        if options_raw:
            try:
                opts = json.loads(options_raw)
                if isinstance(opts, dict):
                    options.update(opts)
            except Exception:
                pass

        result = process_favicon_generator(image_bytes, options)
        return jsonify(result)

    except Exception as e:
        print("Favicon Generation error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'Favicon generation failed'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5029))
    print(f"Favicon Generator Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
