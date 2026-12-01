import os
import sys
import uuid
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from converter import convert_pptx_to_pdf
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
        'service': 'PowerPoint to PDF Conversion Engine',
        'port': 5008,
        'timestamp': int(time.time())
    })

@app.route('/api/convert', methods=['POST'])
def handle_convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No presentation file uploaded. Please select a PPTX file.'}), 400
            
        uploaded_file = request.files['file']
        original_name = uploaded_file.filename or 'presentation.pptx'
        
        valid_extensions = ('.pptx', '.ppt', '.ppsx', '.pptm')
        if not any(original_name.lower().endswith(ext) for ext in valid_extensions):
            return jsonify({'success': False, 'error': 'Unsupported file format. Please upload a PowerPoint (.pptx) presentation.'}), 400
            
        file_id = str(uuid.uuid4())
        input_filename = f"{file_id}_{original_name}"
        input_path = os.path.join(UPLOAD_DIR, input_filename)
        uploaded_file.save(input_path)
        
        # Prepare output PDF
        base_name = os.path.splitext(original_name)[0]
        custom_name = request.form.get('output_filename', '').strip()
        if custom_name:
            if not custom_name.lower().endswith('.pdf'):
                custom_name += '.pdf'
            out_download_name = custom_name
        else:
            out_download_name = f"{base_name}.pdf"
            
        output_filename = f"converted_{file_id}.pdf"
        output_path = os.path.join(OUTPUT_DIR, output_filename)
        
        # Execute high-fidelity conversion
        result = convert_pptx_to_pdf(input_path, output_path)
        
        # Clean up source file
        if os.path.exists(input_path):
            try:
                os.remove(input_path)
            except Exception:
                pass
                
        return jsonify({
            'success': True,
            'file_id': output_filename,
            'download_name': out_download_name,
            'pages_converted': result['pages_converted'],
            'output_size_bytes': result['output_size_bytes'],
            'output_size_formatted': format_size(result['output_size_bytes']),
            'message': 'PowerPoint presentation converted to PDF successfully.'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Conversion failed: {str(e)}'
        }), 500

@app.route('/api/download/<file_id>', methods=['GET'])
def download_pdf(file_id):
    try:
        safe_id = os.path.basename(file_id)
        file_path = os.path.join(OUTPUT_DIR, safe_id)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'Converted file not found or expired.'}), 404
            
        download_name = request.args.get('filename', 'presentation.pdf')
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
    port = int(os.environ.get('PORT', 5008))
    print(f"Starting PowerPoint to PDF Server on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=False)
