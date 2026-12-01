import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.converter import process_svg_to_png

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
        'service': 'SVG to PNG Converter API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No SVG file provided'}), 400

        file = request.files['file']
        if not file.filename:
            return jsonify({'success': False, 'error': 'No SVG file selected'}), 400

        svg_bytes = file.read()
        if not svg_bytes:
            return jsonify({'success': False, 'error': 'Uploaded SVG file is empty'}), 400

        if len(svg_bytes) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'File size exceeds maximum 5MB limit. Please upload an SVG under 5MB.'}), 400

        options = {
            'scale': request.form.get('scale', 1.0),
            'width': request.form.get('width'),
            'height': request.form.get('height'),
            'backgroundColor': request.form.get('backgroundColor', 'transparent')
        }

        options_raw = request.form.get('options')
        if options_raw:
            try:
                opts = json.loads(options_raw)
                options.update(opts)
            except Exception:
                pass

        result = process_svg_to_png(svg_bytes, options)
        return jsonify(result)

    except Exception as e:
        print("SVG to PNG Conversion error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'SVG to PNG conversion failed'}), 500

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5004))
    print(f"SVG to PNG Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
