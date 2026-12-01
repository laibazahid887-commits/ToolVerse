import os
import json
from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
from services.generator import generate_meta_tags

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

app.config['JSON_SORT_KEYS'] = False
if hasattr(app, 'json'):
    app.json.sort_keys = False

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
        'service': 'Meta Tag Generator API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
@app.route('/api/generate', methods=['POST'])
def generate():
    try:
        data = request.get_json(silent=True) or request.form
        result = generate_meta_tags(data)
        response_json = json.dumps(result, sort_keys=False)
        return Response(response_json, mimetype='application/json')

    except Exception as e:
        print("Meta Tag Generator handled exception:", str(e))
        return jsonify({'success': False, 'error': 'Could not generate meta tags. Please check input parameters.'})

@app.errorhandler(Exception)
def handle_global_exception(e):
    return jsonify({'success': False, 'error': 'An unexpected error occurred. Please try again.'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5042))
    print(f"Meta Tag Generator Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
