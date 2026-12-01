import os
import json
from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
from services.analyzer import fetch_and_analyze_meta_tags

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
        'service': 'Meta Tags Analyzer API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json(silent=True) or request.form
        input_data = data.get('inputData', '') or data.get('targetUrl', '')

        result = fetch_and_analyze_meta_tags(input_data)
        response_json = json.dumps(result, sort_keys=False)
        return Response(response_json, mimetype='application/json')

    except Exception as e:
        print("Meta Tags Analyzer handled exception:", str(e))
        return jsonify({'success': False, 'error': 'Could not analyze meta tags. Please check URL or HTML snippet.'})

@app.errorhandler(Exception)
def handle_global_exception(e):
    return jsonify({'success': False, 'error': 'An unexpected error occurred. Please try again.'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5043))
    print(f"Meta Tags Analyzer Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
