import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.resizer import process_photo_kb_resizing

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
        'service': 'Photo Resizer In KB API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No photo file provided'}), 400

        file = request.files['file']
        if not file.filename:
            return jsonify({'success': False, 'error': 'No photo file selected'}), 400

        image_bytes = file.read()
        if not image_bytes:
            return jsonify({'success': False, 'error': 'Uploaded file is empty'}), 400

        if len(image_bytes) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'File size exceeds maximum 5MB limit. Please upload an image under 5MB.'}), 400

        target_kb = float(request.form.get('targetKb', 100.0))

        result = process_photo_kb_resizing(image_bytes, target_kb=target_kb)
        return jsonify(result)

    except Exception as e:
        print("Resizing error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'Photo resizing failed'}), 500

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5047))
    print(f"Photo Resizer In KB Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
