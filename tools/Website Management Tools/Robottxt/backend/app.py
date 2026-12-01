import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from generator import generate_robots_txt, validate_robots_config

load_dotenv()

app = Flask(__name__)
CORS(app)

PORT = int(os.getenv('PORT', 5000))

@app.route('/api/robots/generate', methods=['POST'])
def generate():
    try:
        data = request.get_json() or {}
        config = data.get('config')
        if not config:
            return jsonify({'error': 'Config object is required'}), 400

        content = generate_robots_txt(config)
        health = validate_robots_config(config)

        return jsonify({
            'success': True,
            'content': content,
            'health': health,
            'timestamp': os.popen('date /t').read().strip() if os.name == 'nt' else ''
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'Robots.txt Python Backend API',
        'port': PORT
    })

if __name__ == '__main__':
    print(f"Robots.txt Python Backend Server running on http://localhost:{PORT}")
    app.run(host='0.0.0.0', port=PORT, debug=False)
