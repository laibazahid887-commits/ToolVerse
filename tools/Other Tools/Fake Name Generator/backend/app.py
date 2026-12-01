import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.generator import generate_fake_identity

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
        'service': 'Fake Name Generator API (Python)',
    })

@app.route('/api/convert', methods=['POST', 'GET'])
@app.route('/api/generate', methods=['POST', 'GET'])
def generate():
    try:
        if request.method == 'POST':
            data = request.get_json(silent=True) or request.form
        else:
            data = request.args

        gender = data.get('gender', 'random')
        country = data.get('country', 'US')
        count = int(data.get('count', 1))

        result = generate_fake_identity(gender, country, count)
        return jsonify(result)

    except Exception as e:
        print("Fake Name Generator handled exception:", str(e))
        return jsonify({'success': False, 'error': 'Could not generate names. Please try again.'})

@app.errorhandler(Exception)
def handle_global_exception(e):
    return jsonify({'success': False, 'error': 'An unexpected error occurred. Please try again.'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5035))
    print(f"Fake Name Generator Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
