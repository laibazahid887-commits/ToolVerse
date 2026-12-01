import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.converter import convert_rgb_to_hex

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
        'service': 'RGB to HEX Color Converter API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        data = request.get_json(silent=True) or request.form

        r = data.get('r')
        g = data.get('g')
        b = data.get('b')
        a = data.get('a', 1.0)

        if r is None or g is None or b is None:
            return jsonify({'success': False, 'error': 'Missing required RGB parameters (r, g, b)'}), 400

        result_data = convert_rgb_to_hex(r, g, b, a)
        return jsonify({'success': True, 'data': result_data})

    except Exception as e:
        print("RGB to HEX Conversion error:", str(e))
        return jsonify({'success': False, 'error': str(e) or 'RGB to HEX conversion failed'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5006))
    print(f"RGB to Hex Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
