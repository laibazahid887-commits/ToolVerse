import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.converter import text_to_binary, binary_to_text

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
        'service': 'Text To Binary API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        data = request.get_json(silent=True) or request.form
        direction = data.get('direction', 'text-to-binary')
        input_data = data.get('inputData', '')
        delimiter = data.get('delimiter', 'space')
        bits = int(data.get('bits', 8))

        if direction == 'binary-to-text':
            result = binary_to_text(input_data)
        else:
            result = text_to_binary(input_data, delimiter, bits)

        return jsonify(result)

    except Exception as e:
        print("Text To Binary handled exception:", str(e))
        return jsonify({'success': False, 'error': 'Could not process text to binary conversion. Please check your inputs.'})

@app.errorhandler(Exception)
def handle_global_exception(e):
    return jsonify({'success': False, 'error': 'An unexpected error occurred. Please try again.'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5037))
    print(f"Text To Binary Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
