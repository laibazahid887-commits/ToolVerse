import os
import uuid
import time
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from converter import convert_pdf_to_jpg

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')
UPLOAD_DIR = os.path.join(BASE_DIR, 'temp_uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'temp_outputs')

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_DIR)
CORS(app)

def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"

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
        'service': 'PDF to JPG Conversion Engine',
        'port': 5007,
        'timestamp': int(time.time())
    })

@app.route('/api/convert', methods=['POST'])
def handle_convert():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded. Please select a PDF file.'}), 400
            
        uploaded_file = request.files['file']
        original_name = uploaded_file.filename or 'document.pdf'
        
        if not original_name.lower().endswith('.pdf'):
            return jsonify({'success': False, 'error': 'Unsupported file format. Please upload a valid PDF document.'}), 400
            
        file_id = str(uuid.uuid4())
        input_filename = f"{file_id}_{original_name}"
        input_path = os.path.join(UPLOAD_DIR, input_filename)
        uploaded_file.save(input_path)
        
        base_name = os.path.splitext(original_name)[0]
        
        # Execute conversion
        result = convert_pdf_to_jpg(input_path, OUTPUT_DIR, file_id)
        
        # Cleanup uploaded temporary PDF
        if os.path.exists(input_path):
            try:
                os.remove(input_path)
            except Exception:
                pass
                
        # Primary download information - always ZIP containing all page images
        primary_file = result['zip_filename']
        download_name = f"{base_name}_images.zip"
        download_type = "zip"
            
        # Build preview URLs and download links for all pages
        pages_data = []
        for p in result['page_images']:
            pages_data.append({
                'page_number': p['page_number'],
                'filename': p['filename'],
                'download_name': f"{base_name}_page_{p['page_number']}.jpg",
                'preview_url': f"/api/preview/{p['filename']}",
                'download_url': f"/api/download/{p['filename']}?name={base_name}_page_{p['page_number']}.jpg",
                'size_formatted': format_size(p['size_bytes'])
            })
            
        return jsonify({
            'success': True,
            'file_id': file_id,
            'primary_file': primary_file,
            'download_name': download_name,
            'download_url': f"/api/download/{primary_file}?name={download_name}",
            'download_type': download_type,
            'is_multi_page': result['is_multi_page'],
            'total_pages': result['total_pages'],
            'pages': pages_data,
            'total_size_bytes': result['total_size_bytes'],
            'total_size_formatted': format_size(result['total_size_bytes']),
            'message': 'PDF converted to high-resolution JPG successfully.'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Conversion error: {str(e)}'
        }), 500

@app.route('/api/preview/<filename>', methods=['GET'])
def preview_image(filename):
    try:
        safe_name = os.path.basename(filename)
        file_path = os.path.join(OUTPUT_DIR, safe_name)
        if not os.path.exists(file_path):
            return jsonify({'success': False, 'error': 'Preview image not found.'}), 404
        return send_file(file_path, mimetype='image/jpeg')
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    try:
        safe_name = os.path.basename(filename)
        file_path = os.path.join(OUTPUT_DIR, safe_name)
        
        if not os.path.exists(file_path):
            return jsonify({'success': False, 'error': 'Requested file not found or expired.'}), 404
            
        custom_name = request.args.get('name', safe_name)
        mimetype = 'application/zip' if safe_name.endswith('.zip') else 'image/jpeg'
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=custom_name,
            mimetype=mimetype
        )
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    print("==================================================")
    print(" PDF to JPG Engine Service Running on Port 5007")
    print(" Access URL: http://127.0.0.1:5007")
    print("==================================================")
    app.run(host='0.0.0.0', port=5007, debug=False)
