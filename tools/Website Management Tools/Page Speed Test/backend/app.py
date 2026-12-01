import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

from services.page_speed_service import analyze_page_speed
from services.supabase_service import save_test_result, get_recent_history, get_test_by_id

frontend_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
app = Flask(__name__, static_folder=frontend_folder, static_url_path='')
CORS(app)

PORT = int(os.getenv('PORT', 3010))

# Serve Frontend Root
@app.route('/')
def serve_index():
    return send_from_directory(frontend_folder, 'index.html')

# Serve static frontend assets (css, js, images)
@app.route('/<path:filename>')
def serve_static(filename):
    if os.path.exists(os.path.join(frontend_folder, filename)):
        return send_from_directory(frontend_folder, filename)
    return send_from_directory(frontend_folder, 'index.html')

# Health Check Endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'service': 'Page Speed Test Python Backend',
        'port': PORT
    })

# Run Speed Test Endpoint
@app.route('/api/speed-test', methods=['POST'])
def run_speed_test():
    try:
        data = request.get_json(silent=True) or request.form.to_dict() or {}
        target_url = data.get('url', '').strip()
        strategy = data.get('strategy', 'desktop')

        if not target_url:
            return jsonify({'error': 'Target URL is required'}), 400

        print(f"[PageSpeed Python] Starting audit for URL: {target_url} ({strategy})")
        result = analyze_page_speed(target_url, strategy)

        # Save to database / memory
        saved = save_test_result(result)

        return jsonify({
            'success': True,
            'data': result,
            'savedId': saved.get('id')
        })
    except Exception as error:
        print(f"[PageSpeed Error]: {error}")
        return jsonify({
            'error': 'Failed to analyze page speed',
            'details': str(error)
        }), 500

# Get History Endpoint
@app.route('/api/history', methods=['GET'])
def fetch_history():
    try:
        limit_val = request.args.get('limit', 10)
        try:
            limit = int(limit_val)
        except ValueError:
            limit = 10
        history = get_recent_history(limit)
        return jsonify({'success': True, 'history': history})
    except Exception as error:
        return jsonify({'error': 'Failed to fetch history', 'details': str(error)}), 500

# Get Single Test Result by ID
@app.route('/api/test/<test_id>', methods=['GET'])
def get_single_test(test_id):
    try:
        test = get_test_by_id(test_id)
        if not test:
            return jsonify({'error': 'Test record not found'}), 404
        return jsonify({'success': True, 'data': test})
    except Exception as error:
        return jsonify({'error': 'Failed to fetch test report', 'details': str(error)}), 500

if __name__ == '__main__':
    print(f"Page Speed Test Python Backend Server running on http://localhost:{PORT}")
    app.run(host='0.0.0.0', port=PORT, debug=False)
