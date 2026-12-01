import io
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/api/test', methods=['POST'])
def test_endpoint():
    f = request.files.get('file')
    if not f:
        return jsonify({'error': 'no file'}), 400
    try:
        content = f.read()
        return jsonify({'status': 'ok', 'size': len(content), 'name': f.filename})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

client = app.test_client()

# Simulate sending file
payload = {'file': (io.BytesIO(b'%PDF-1.4 test document'), 'test.pdf', 'application/pdf')}
res = client.post('/api/test', data=payload)
print("Normal post:", res.status_code, res.get_json())
