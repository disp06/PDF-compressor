import os
import subprocess
from flask import Flask, request, send_file, render_template, jsonify
from werkzeug.utils import secure_filename
import uuid
import shutil
import whichcraft

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
COMPRESSED_FOLDER = 'compressed'
ALLOWED_EXTENSIONS = {'pdf'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['COMPRESSED_FOLDER'] = COMPRESSED_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(COMPRESSED_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def find_ghostscript():
    """
    Locate Ghostscript executable
    """
    possible_names = ['gswin64c', 'gswin32c', 'gs']  # Common Ghostscript executable names
    for name in possible_names:
        try:
            path = whichcraft.which(name)
            if path:
                return path
        except Exception:
            continue
    return None

def compress_pdf(input_path, output_path, compression_level):
    """
    Compress PDF using Ghostscript
    compression_level: 'low' (max compression), 'medium' (optimal), 'high' (best quality)
    """
    gs_executable = find_ghostscript()
    if not gs_executable:
        print("Error: Ghostscript executable not found. Please ensure Ghostscript is installed and added to PATH.")
        return False

    quality_settings = {
        'low': '/screen',      # Lowest quality, smallest size
        'medium': '/ebook',    # Balanced quality/size
        'high': '/prepress'    # High quality, larger size
    }
    
    gs_command = [
        gs_executable,
        '-sDEVICE=pdfwrite',
        '-dCompatibilityLevel=1.4',
        f'-dPDFSETTINGS={quality_settings[compression_level]}',
        '-dNOPAUSE',
        '-dQUIET',
        '-dBATCH',
        f'-sOutputFile={output_path}',
        input_path
    ]
    
    try:
        subprocess.run(gs_command, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Ghostscript error: {e.stderr}")
        return False
    except FileNotFoundError:
        print(f"Error: Ghostscript executable '{gs_executable}' not found.")
        return False
    except Exception as e:
        print(f"Unexpected error during compression: {str(e)}")
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        return jsonify({'filename': unique_filename}), 200
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/compress/<filename>', methods=['POST'])
def compress_file(filename):
    compression_level = request.form.get('compression_level')
    if compression_level not in ['low', 'medium', 'high']:
        return jsonify({'error': 'Invalid compression level'}), 400
    
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    output_filename = f"compressed_{filename}"
    output_path = os.path.join(app.config['COMPRESSED_FOLDER'], output_filename)
    
    if not os.path.exists(input_path):
        return jsonify({'error': 'File not found'}), 404
    
    success = compress_pdf(input_path, output_path, compression_level)
    if success:
        return jsonify({'compressed_filename': output_filename}), 200
    return jsonify({'error': 'Compression failed. Ensure Ghostscript is installed and in PATH.'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    file_path = os.path.join(app.config['COMPRESSED_FOLDER'], filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404

@app.route('/cleanup/<filename>')
def cleanup(filename):
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    compressed_path = os.path.join(app.config['COMPRESSED_FOLDER'], f"compressed_{filename}")
    
    try:
        if os.path.exists(upload_path):
            os.remove(upload_path)
        if os.path.exists(compressed_path):
            os.remove(compressed_path)
        return jsonify({'status': 'cleaned'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Print PATH for debugging
    print("System PATH:", os.environ.get('PATH'))
    gs_path = find_ghostscript()
    print(f"Ghostscript found at: {gs_path if gs_path else 'Not found'}")
    app.run(host='0.0.0.0', port=5757, debug=True)