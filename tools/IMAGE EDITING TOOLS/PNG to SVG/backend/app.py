import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.tracer import process_png_to_svg

app = Flask(__name__, static_folder='../frontend')
CORS(app)

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/health', methods=['GET'])
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'service': 'PNG to SVG Vector Path Extraction API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No PNG image file provided'}), 400

        file = request.files['file']
        if not file.filename:
            return jsonify({'success': False, 'error': 'No image file selected'}), 400

        png_bytes = file.read()
        if not png_bytes:
            return jsonify({'success': False, 'error': 'Uploaded file is empty'}), 400

        if len(png_bytes) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'File size exceeds maximum 5MB limit. Please upload an image under 5MB.'}), 400

        options = {
            'mode': request.form.get('mode', 'color'),
            'quality': request.form.get('quality', 'medium'),
            'numberofcolors': request.form.get('numberofcolors', 16),
            'threshold': request.form.get('threshold', 128)
        }

        options_raw = request.form.get('options')
        if options_raw:
            try:
                opts = json.loads(options_raw)
                options.update(opts)
            except Exception:
                pass

        result = process_png_to_svg(png_bytes, options)
        return jsonify(result)

    except Exception as e:
        print("PNG to SVG Conversion error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'PNG to SVG vector tracing failed'}), 500

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5003))
    print(f"PNG to SVG Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
