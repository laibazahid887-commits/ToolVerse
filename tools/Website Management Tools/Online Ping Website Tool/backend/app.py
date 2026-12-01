import os
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from dotenv import load_dotenv

from services.ping_service import stream_ping_audit_generator, execute_ping_audit
from services.supabase_client import save_ping_record, get_ping_history

load_dotenv()

app = Flask(__name__)
CORS(app)

PORT = int(os.getenv("PORT", 5001))

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "Online Ping Tool API (Python Flask)",
        "timestamp": os.popen('date /t').read().strip() if os.name == 'nt' else ''
    })

@app.route('/api/ping-stream', methods=['GET'])
def ping_stream():
    target = request.args.get('target', '').strip()
    category = request.args.get('category', 'Other').strip()

    if not target:
        return jsonify({"error": "Target URL or domain is required."}), 400

    print(f"[Ping Stream Request] Target: {target}, Category: {category}")
    
    return Response(
        stream_ping_audit_generator(target, category),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'X-Accel-Buffering': 'no'
        }
    )

@app.route('/api/ping', methods=['POST'])
def ping_api():
    try:
        data = request.get_json() or {}
        target = data.get('target', '').strip()
        category = data.get('category', 'Other').strip()

        if not target:
            return jsonify({"error": "Target URL or domain is required."}), 400

        print(f"[Ping API Request] Target: {target}, Category: {category}")
        audit_data = execute_ping_audit(target, category)
        saved_record = save_ping_record(audit_data)

        return jsonify({
            "success": True,
            "data": audit_data,
            "recordId": saved_record.get("id") if saved_record else None
        })
    except Exception as err:
        print(f"[Ping API Error]: {err}")
        return jsonify({
            "success": False,
            "error": str(err)
        }), 422

@app.route('/api/history', methods=['GET'])
def history_api():
    try:
        limit = int(request.args.get('limit', 20))
        history = get_ping_history(limit)
        return jsonify({
            "success": True,
            "history": history
        })
    except Exception as err:
        print(f"[History API Error]: {err}")
        return jsonify({
            "success": False,
            "error": "Failed to retrieve ping history."
        }), 500

if __name__ == '__main__':
    print("===========================================")
    print(f"Online Ping Python Backend running on port {PORT}")
    print("===========================================")
    app.run(host='0.0.0.0', port=PORT, debug=True)
