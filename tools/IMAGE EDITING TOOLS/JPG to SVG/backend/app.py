import os
from flask import Flask, request, jsonify, Response, send_from_directory
from flask_cors import CORS
from services.tracer import convert_jpg_to_svg

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Serve Frontend
@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

# Health Check
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'service': 'JPG to SVG Vector Converter API (Python)',
    })

# Conversion Route
@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No image file uploaded.'}), 400

        file = request.files['file']
        if not file.filename or not file.filename.lower().endswith(('.jpg', '.jpeg')):
            return jsonify({'error': 'Only .jpg or .jpeg image files are allowed.'}), 400

        image_bytes = file.read()
        if not image_bytes:
            return jsonify({'error': 'Uploaded file is empty.'}), 400

        params = {
            'mode': request.form.get('mode', 'bw'),
            'quality': request.form.get('quality', 'medium'),
            'threshold': request.form.get('threshold', 0),
            'colorCount': request.form.get('colorCount', 8),
            'turdSize': request.form.get('turdSize', 2),
            'optTolerance': request.form.get('optTolerance', 0.4),
            'removeBackground': request.form.get('removeBackground', 'true'),
        }

        svg_result = convert_jpg_to_svg(image_bytes, params)

        return Response(svg_result, mimetype='image/svg+xml', status=200)

    except Exception as e:
        print('Vector tracing error:', str(e))
        return jsonify({'error': str(e) or 'Failed to convert JPG to SVG vector graphics.'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print(f"JPG to SVG Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
