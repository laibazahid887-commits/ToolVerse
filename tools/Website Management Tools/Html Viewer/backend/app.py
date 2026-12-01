import os
import datetime
from urllib.parse import urlparse
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import requests

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app)

# Serve Frontend HTML
@app.route('/')
def serve_index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

# Health Check Endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'service': 'HTML Viewer Python Backend',
        'timestamp': datetime.datetime.now(datetime.timezone.utc).isoformat()
    })

# Proxy URL Fetcher Endpoint
@app.route('/api/fetch-url', methods=['GET'])
def fetch_url():
    url = request.args.get('url')
    if not url:
        return jsonify({'error': 'URL parameter is required.'}), 400

    target_url = url.strip()
    if not (target_url.startswith('http://') or target_url.startswith('https://')):
        target_url = 'https://' + target_url

    # Validate URL syntax
    try:
        parsed = urlparse(target_url)
        if not parsed.netloc:
            return jsonify({'error': 'Invalid URL format.'}), 400
    except Exception:
        return jsonify({'error': 'Invalid URL format.'}), 400

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5'
    }

    try:
        response = requests.get(target_url, headers=headers, timeout=10)
        if not response.ok:
            return jsonify({
                'error': f'Target website returned status {response.status_code}: {response.reason}'
            }), response.status_code

        html_text = response.text
        return jsonify({
            'success': True,
            'url': target_url,
            'htmlLength': len(html_text),
            'html': html_text
        })
    except requests.exceptions.Timeout:
        return jsonify({'error': 'Failed to fetch URL: Request timed out after 10 seconds'}), 500
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Failed to fetch URL: {str(e)}'}), 500

if __name__ == '__main__':
    print("[INFO] HTML Viewer Python Backend running on http://localhost:5001")
    app.run(host='0.0.0.0', port=5001, debug=True)
