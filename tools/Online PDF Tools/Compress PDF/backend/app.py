import os
import sys
import uuid
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from compressor import compress_pdf

FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')
UPLOAD_DIR = os.path.join(BASE_DIR, 'temp_uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'temp_outputs')

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(FRONTEND_DIR, path)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'Compress PDF Optimization Engine',
        'port': 5009,
        'timestamp': int(time.time())
    })

@app.route('/api/compress', methods=['POST'])
def handle_compress():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No document uploaded. Please select a PDF file.'}), 400
            
        uploaded_file = request.files['file']
        original_name = uploaded_file.filename or 'document.pdf'
        
        if not original_name.lower().endswith('.pdf'):
            return jsonify({'success': False, 'error': 'Unsupported file format. Please upload a PDF (.pdf) file.'}), 400
            
        compression_level = request.form.get('level', 'recommended').lower()
        if compression_level not in ('extreme', 'recommended', 'low'):
            compression_level = 'recommended'
            
        file_id = str(uuid.uuid4())
        input_filename = f"{file_id}_{original_name}"
        input_path = os.path.join(UPLOAD_DIR, input_filename)
        uploaded_file.save(input_path)
        
        # Output PDF naming
        base_name = os.path.splitext(original_name)[0]
        out_download_name = f"{base_name}_compressed.pdf"
        
        output_filename = f"compressed_{file_id}.pdf"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        
        # Execute compression
        result = compress_pdf(input_path, output_path, level=compression_level)
        
        # Cleanup uploaded source file
        if os.path.exists(input_path):
            try:
                os.remove(input_path)
            except Exception:
                pass
                
        return jsonify({
            'success': True,
            'file_id': output_filename,
            'download_name': out_download_name,
            'initial_size_bytes': result['initial_size_bytes'],
            'initial_size_formatted': format_size(result['initial_size_bytes']),
            'final_size_bytes': result['final_size_bytes'],
            'final_size_formatted': format_size(result['final_size_bytes']),
            'saved_bytes': result['saved_bytes'],
            'saved_formatted': format_size(result['saved_bytes']),
            'percent_saved': result['percent_saved'],
            'page_count': result['page_count'],
            'level': result['level'],
            'message': 'PDF document compressed successfully.'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Compression failed: {str(e)}'
        }), 500

@app.route('/api/download/<file_id>', methods=['GET'])
def download_pdf(file_id):
    try:
        safe_id = os.path.basename(file_id)
        file_path = os.path.join(OUTPUT_DIR, safe_id)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'Compressed file not found or expired.'}), 404
            
        download_name = request.args.get('filename', 'document_compressed.pdf')
        if not download_name.lower().endswith('.pdf'):
            download_name += '.pdf'
            
        return send_file(
            file_path,
            as_attachment=True,
            download_name=download_name,
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def format_size(bytes_num):
    if bytes_num < 1024:
        return f"{bytes_num} B"
    elif bytes_num < 1024 * 1024:
        return f"{bytes_num / 1024:.1f} KB"
    else:
        return f"{bytes_num / (1024 * 1024):.2f} MB"

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5009))
    print(f"Starting Compress PDF Server on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=False)
