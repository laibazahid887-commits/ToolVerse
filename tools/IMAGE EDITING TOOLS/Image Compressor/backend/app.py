import os
import traceback
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.compressor import process_universal_image_compression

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
        'service': 'Image Compressor API (Python)',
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

        quality = int(request.form.get('quality', 75))

        result = process_universal_image_compression(image_bytes, quality=quality)
        return jsonify(result)

    except Exception as e:
        traceback.print_exc()
        print("Image Compression error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'Image compression failed'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5024))
    print(f"Image Compressor Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
