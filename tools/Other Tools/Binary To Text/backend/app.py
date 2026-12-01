import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.decoder import binary_to_text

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
        'service': 'Binary To Text API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
def convert():
    try:
        data = request.get_json(silent=True) or request.form
        input_data = data.get('inputData', '')

        result = binary_to_text(input_data)
        return jsonify(result)

    except Exception as e:
        print("Binary To Text handled exception:", str(e))
        return jsonify({'success': False, 'error': 'Could not decode binary text. Please ensure valid 0s and 1s binary input.'})

@app.errorhandler(Exception)
def handle_global_exception(e):
    return jsonify({'success': False, 'error': 'An unexpected error occurred. Please try again.'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5038))
    print(f"Binary To Text Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
