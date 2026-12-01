import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.converter import process_video_to_gif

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
        'service': 'Video To GIF Converter API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No video file provided'}), 400

        file = request.files['file']
        if not file.filename:
            return jsonify({'success': False, 'error': 'No video file selected'}), 400

        video_bytes = file.read()
        if not video_bytes:
            return jsonify({'success': False, 'error': 'Uploaded file is empty'}), 400

        if len(video_bytes) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'Video size exceeds maximum 5MB limit. Please upload a video under 5MB.'}), 400

        filename = file.filename or 'video.mp4'
        _, ext = os.path.splitext(filename)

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
            'width': int(width),
            'ext': ext or '.mp4'
        }

        result = process_video_to_gif(video_bytes, options)
        return jsonify(result)

    except Exception as e:
        import traceback
        traceback.print_exc()
        print("Video to GIF Conversion error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'Video to GIF conversion failed'}), 500

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5046))
    print(f"Video To GIF Converter Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
