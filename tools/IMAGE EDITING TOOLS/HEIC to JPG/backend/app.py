import os
import sys
import json
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

_backend_dir = Path(__file__).resolve().parent
_services_dir = _backend_dir / "services"

if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))
if str(_services_dir) not in sys.path:
    sys.path.insert(0, str(_services_dir))

try:
    import importlib.util
    _conv_spec = importlib.util.spec_from_file_location("heic_jpg_converter_service", str(_services_dir / "converter.py"))
    _conv_mod = importlib.util.module_from_spec(_conv_spec)
    _conv_spec.loader.exec_module(_conv_mod)
    process_heic_to_jpg = _conv_mod.process_heic_to_jpg
except Exception:
    from services.converter import process_heic_to_jpg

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
        'service': 'HEIC to JPG Converter API (Python)',
    })

@app.route('/api/preview', methods=['POST'])
def preview():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        file = request.files['file']
        image_bytes = file.read()
        if not image_bytes:
            return jsonify({'success': False, 'error': 'Empty file'}), 400
        if len(image_bytes) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'File size exceeds maximum 5MB limit'}), 400
        result = process_heic_to_jpg(image_bytes, {'quality': 60})
        return jsonify({'success': True, 'previewUrl': result.get('jpgBase64')})
    except (ValueError, TypeError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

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

        if len(image_bytes) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'File size exceeds maximum 5MB limit. Please upload an image under 5MB.'}), 400

        options = {'quality': 90}
        options_raw = request.form.get('options')
        if options_raw:
            try:
                opts = json.loads(options_raw)
                options.update(opts)
            except Exception:
                pass

        result = process_heic_to_jpg(image_bytes, options)
        return jsonify(result)

    except (ValueError, TypeError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        print("HEIC Conversion error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'HEIC to JPG conversion failed'}), 500

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5006))
    print(f"HEIC to JPG Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
