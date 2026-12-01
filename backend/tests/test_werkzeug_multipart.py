from flask import Flask, request
import io

app = Flask(__name__)
@app.route('/test', methods=['POST'])
def test():
    files = request.files.getlist('files')
    return {
        'files_count': len(files),
        'files_names': [f.filename for f in files]
    }

c = app.test_client()
data = {
    'files': [(io.BytesIO(b'abc'), 'a.txt', 'text/plain')]
}

# Simulate passing incoming Content-Type header with an old boundary
bad_headers = {
    'Content-Type': 'multipart/form-data; boundary=old-boundary-123',
    'Content-Length': '500'
}
try:
    res = c.post('/test', data=data, headers=bad_headers)
    print("With bad headers status:", res.status_code, "data:", res.get_data(as_text=True)[:200])
except Exception as e:
    print("With bad headers exception:", type(e), e)

# Now strip Content-Type and Content-Length
good_headers = {k: v for k, v in bad_headers.items() if k.lower() not in ['content-type', 'content-length']}
res2 = c.post('/test', data=data, headers=good_headers)
print("With good headers status:", res2.status_code, "json:", res2.get_json())
