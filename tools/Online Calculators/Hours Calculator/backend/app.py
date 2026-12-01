import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from services.calculator import process_hours_calculation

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
        'service': 'Hours Calculator API (Python)',
    })

@app.route('/api/convert', methods=['POST'])
@app.route('/api/calculate', methods=['POST'])
def calculate():
    try:
        data = request.get_json(silent=True) or request.form
        start_time = data.get('startTime')
        end_time = data.get('endTime')

        if not start_time or not end_time:
            return jsonify({'success': False, 'error': 'Both Start Time and End Time are required.'})

        break_minutes = int(data.get('breakMinutes', 0))

        result = process_hours_calculation(start_time, end_time, break_minutes)
        return jsonify(result)

    except Exception as e:
        print("Hours Calculator handled exception:", str(e))
        return jsonify({'success': False, 'error': 'Could not calculate worked hours. Please check your time entries.'})

@app.errorhandler(Exception)
def handle_global_exception(e):
    return jsonify({'success': False, 'error': 'An unexpected error occurred. Please try again.'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5034))
    print(f"Hours Calculator Backend running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)

