import os
import json
from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
from services.viewer import process_json_view

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# CRITICAL: Preserve exact JSON key order as entered by user (disable alphabetical sorting)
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
        'service': 'JSON Viewer API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
@app.route('/api/process', methods=['POST'])
def process():
    try:
        data = request.get_json(silent=True) or request.form
        json_input = data.get('inputData', '')

        result = process_json_view(json_input)
        # Return response using json.dumps to guarantee strict key order preservation
        response_json = json.dumps(result, sort_keys=False)
        return Response(response_json, mimetype='application/json')

    except Exception as e:
        print("JSON Viewer handled exception:", str(e))
        return jsonify({'success': False, 'error': 'Could not process JSON input. Please ensure valid JSON structure.'})

@app.errorhandler(Exception)
def handle_global_exception(e):
    return jsonify({'success': False, 'error': 'An unexpected error occurred. Please try again.'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5039))
    print(f"JSON Viewer Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
