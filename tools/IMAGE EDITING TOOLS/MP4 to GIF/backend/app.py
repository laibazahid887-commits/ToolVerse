import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.converter import process_mp4_to_gif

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
        'service': 'MP4 to GIF Video Converter Engine (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No MP4 video file provided'}), 400

        file = request.files['file']
        if not file.filename:
            return jsonify({'success': False, 'error': 'No video file selected'}), 400

        mp4_bytes = file.read()
        if not mp4_bytes:
            return jsonify({'success': False, 'error': 'Uploaded file is empty'}), 400

        if len(mp4_bytes) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'Video size exceeds maximum 5MB limit. Please upload a video under 5MB.'}), 400

        fps = request.form.get('fps', 12)
        width = request.form.get('width', 480)

        options_raw = request.form.get('options')
        if options_raw:
            try:
                opts = json.loads(options_raw)
                fps = opts.get('fps', fps)
                width = opts.get('width', width)
            except Exception:
                pass

        options = {
            'fps': int(fps),
            'width': int(width)
        }

        result = process_mp4_to_gif(mp4_bytes, options)
        return jsonify(result)

    except Exception as e:
        print("MP4 to GIF Conversion error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'MP4 to GIF conversion failed'}), 500

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5005))
    print(f"MP4 to GIF Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
