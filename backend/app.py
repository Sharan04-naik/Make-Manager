import os
from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
from utils.file_ops import convert_file, merge_files, file_stats
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'outputs')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route('/api/stats', methods=['GET'])
def get_stats():
    stats = file_stats(UPLOAD_FOLDER, OUTPUT_FOLDER)
    return jsonify(stats)

@app.route('/api/convert/<target_format>', methods=['POST'])
def convert(target_format):
    if 'file' not in request.files and 'files' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    files = request.files.getlist('files')
    if not files:
        # Fallback to single file input if 'files' is empty but 'file' exists
        if 'file' in request.files:
            files = [request.files['file']]
        else:
            return jsonify({'error': 'No selected file'}), 400

    saved_paths = []
    for file in files:
        if file.filename == '': continue
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        saved_paths.append(filepath)

    if not saved_paths:
        return jsonify({'error': 'No valid files saved'}), 400

    try:
        from utils.file_ops import convert_batch, log_history # Delayed import or ensure it's imported
        
        if len(saved_paths) == 1:
            # Single file behavior
            output_path = convert_file(saved_paths[0], target_format, OUTPUT_FOLDER)
            if output_path:
                 log_history(os.path.basename(output_path), files[0].filename, f'Convert to {target_format}', output_path)
        else:
            # Batch behavior
            output_path = convert_batch(saved_paths, target_format, OUTPUT_FOLDER)
            if output_path:
                 log_history(os.path.basename(output_path), f"Batch ({len(files)} files)", f'Batch Convert to {target_format}', output_path)

        if output_path and os.path.exists(output_path):
            return send_file(output_path, as_attachment=True)
        else:
            return jsonify({'error': 'Conversion failed'}), 500
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/merge', methods=['POST'])
def merge():
    if 'files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400
    
    files = request.files.getlist('files')
    if not files or len(files) < 2:
        return jsonify({'error': 'At least 2 files required'}), 400

    saved_paths = []
    for file in files:
        if file.filename == '': continue
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        saved_paths.append(filepath)

    try:
        from utils.file_ops import log_history # ensure import
        output_path = merge_files(saved_paths, OUTPUT_FOLDER)
        
        if output_path:
             log_history(os.path.basename(output_path), f"Merged ({len(files)} files)", 'Merge', output_path)
             
        return send_file(output_path, as_attachment=True)
    except Exception as e:
         print(f"Merge Error: {e}")
         return jsonify({'error': str(e)}), 500

@app.route('/api/clean', methods=['POST'])
def clean():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    try:
        from utils.file_ops import remove_watermark, log_history
        output_path = remove_watermark(filepath, OUTPUT_FOLDER)
        
        # Log
        log_history(os.path.basename(output_path), file.filename, 'Clean', output_path)
        
        return send_file(output_path, as_attachment=True)
    except Exception as e:
         print(f"Clean Error: {e}")
         return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history_log():
    from utils.file_ops import get_history
    return jsonify(get_history())

@app.route('/api/restore/<filename>', methods=['GET'])
def restore_file(filename):
    # Security check: prevent ../ traversal
    safe_name = secure_filename(filename)
    file_path = os.path.join(OUTPUT_FOLDER, safe_name)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
