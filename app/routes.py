# app/routes.py
import os
from flask import render_template, request, send_from_directory, flash, redirect
from app import app
from app.core.compressor import HuffmanCompressor
from app.core.decompressor import HuffmanDecompressor

UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
PROCESSED_FOLDER = os.path.join(os.getcwd(), 'processed')

def format_size(size):
    power = 2**10
    n = 0
    power_labels = {0 : 'Bytes', 1: 'KB', 2: 'MB', 3: 'GB'}
    while size > power:
        size /= power
        n += 1
    return f"{size:.2f} {power_labels[n]}"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
            
        file = request.files['file']
        action = request.form.get('action')

        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        input_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(input_path)
        original_size = os.path.getsize(input_path)

        if action == 'compress':
            if not file.filename.endswith('.txt'):
                flash('Error: Please upload a .txt file.')
                return redirect(request.url)

            output_filename = file.filename.replace('.txt', '.huf')
            output_path = os.path.join(PROCESSED_FOLDER, output_filename)

            try:
                compressor = HuffmanCompressor()
                compressor.compress(input_path, output_path)
                
                compressed_size = os.path.getsize(output_path)
                reduction = ((original_size - compressed_size) / original_size) * 100
                
                return render_template('result.html', 
                                       action='Compression',
                                       filename=output_filename,
                                       original_size=format_size(original_size),
                                       final_size=format_size(compressed_size),
                                       difference=f"{reduction:.2f}% Smaller",
                                       tree_graph=None)
            except Exception as e:
                flash(f"Error: {str(e)}")
                return redirect(request.url)

        elif action == 'decompress':
            if not file.filename.endswith('.huf'):
                flash('Error: Please upload a .huf file.')
                return redirect(request.url)

            output_filename = file.filename.replace('.huf', '_restored.txt')
            output_path = os.path.join(PROCESSED_FOLDER, output_filename)

            try:
                decompressor = HuffmanDecompressor()
                decompressor.decompress(input_path, output_path)
                restored_size = os.path.getsize(output_path)
                
                return render_template('result.html', 
                                       action='Decompression',
                                       filename=output_filename,
                                       original_size=format_size(original_size),
                                       final_size=format_size(restored_size),
                                       difference="File Restored",
                                       tree_graph=None)
            except Exception as e:
                flash(f"Error: {str(e)}")
                return redirect(request.url)

    return render_template('index.html')

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(PROCESSED_FOLDER, filename, as_attachment=True)