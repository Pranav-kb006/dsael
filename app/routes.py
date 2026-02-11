# app/routes.py
import os
import time
import struct
from flask import render_template, request, send_from_directory, flash, redirect
from app import app
from app.core.compressor import HuffmanCompressor
from app.core.decompressor import HuffmanDecompressor
from app.core.lzw import LZWCompressor, LZWDecompressor
from app.core.structures import LRUCache

UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
PROCESSED_FOLDER = os.path.join(os.getcwd(), 'processed')

# --- NEW: Global LRU Cache (Capacity 5) ---
recent_files_cache = LRUCache(5)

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

        # --- NEW: Update LRU Cache ---
        recent_files_cache.put(file.filename, {
            'name': file.filename,
            'size': format_size(original_size),
            'type': file.filename.split('.')[-1]
        })

        if action == 'compress':
            if not file.filename.endswith('.txt'):
                flash('Error: Only .txt files are supported for Huffman compression.')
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
                flash('Error: Only .huf files are supported for Huffman decompression.')
                return redirect(request.url)

            output_filename = file.filename.replace('.huf', '_restored.txt')
            output_path = os.path.join(PROCESSED_FOLDER, output_filename)

            try:
                decompressor = HuffmanDecompressor()
                decompressor.decompress(input_path, output_path)
                restored_size = os.path.getsize(output_path)
                
                return render_template('result.html', 
                                       action='Huffman Decompression',
                                       filename=output_filename,
                                       original_size=format_size(original_size),
                                       final_size=format_size(restored_size),
                                       difference="File Restored",
                                       tree_graph=None)
            except Exception as e:
                flash(f"Error (Huffman): {str(e)}")
                return redirect(request.url)

        # --- NEW: LZW Specific Actions ---
        elif action == 'compress_lzw':
            if not file.filename.endswith('.txt'):
                flash('Error: Only .txt files are supported for LZW compression.')
                return redirect(request.url)

            output_filename = file.filename.replace('.txt', '.lzw')
            output_path = os.path.join(PROCESSED_FOLDER, output_filename)

            try:
                with open(input_path, 'r', encoding='utf-8') as f:
                    text_content = f.read().rstrip()

                compressor = LZWCompressor()
                compressor.compress_to_file(text_content, output_path)
                
                compressed_size = os.path.getsize(output_path)
                reduction = ((original_size - compressed_size) / original_size) * 100
                
                return render_template('result.html', 
                                       action='LZW Compression',
                                       filename=output_filename,
                                       original_size=format_size(original_size),
                                       final_size=format_size(compressed_size),
                                       difference=f"{reduction:.2f}% Smaller",
                                       tree_graph=None)
            except Exception as e:
                flash(f"Error: {str(e)}")
                return redirect(request.url)

        elif action == 'decompress_lzw':
            if not file.filename.endswith('.lzw'):
                flash('Error: Only .lzw files are supported for LZW decompression.')
                return redirect(request.url)

            output_filename = file.filename.replace('.lzw', '_lzw_restored.txt')
            output_path = os.path.join(PROCESSED_FOLDER, output_filename)
            
            try:
                decompressor = LZWDecompressor()
                decompressor.decompress_from_file(input_path, output_path)
                restored_size = os.path.getsize(output_path)
                
                return render_template('result.html', 
                                       action='LZW Decompression',
                                       filename=output_filename,
                                       original_size=format_size(original_size),
                                       final_size=format_size(restored_size),
                                       difference="File Restored",
                                       tree_graph=None)
            except Exception as e:
                flash(f"Error (LZW): {str(e)}")
                return redirect(request.url)

        # --- NEW: Action 'compare' ---
        elif action == 'compare':
            if not file.filename.endswith('.txt'):
                flash('Error: Only .txt files are supported for comparison.')
                return redirect(request.url)
            
            try:
                # 1. Run Huffman
                start_time = time.time()
                huff_comp = HuffmanCompressor()
                huff_out_filename = file.filename.replace('.txt', '.huf')
                huff_out = os.path.join(PROCESSED_FOLDER, huff_out_filename)
                huff_comp.compress(input_path, huff_out)
                huff_time = (time.time() - start_time) * 1000 # ms
                huff_size = os.path.getsize(huff_out)

                # 2. Run LZW
                with open(input_path, 'r', encoding='utf-8') as f:
                     text_content = f.read().rstrip()

                start_time = time.time()
                lzw_comp = LZWCompressor()
                # Save with actual filename for download
                lzw_out_filename = file.filename.replace('.txt', '.lzw')
                lzw_out_path = os.path.join(PROCESSED_FOLDER, lzw_out_filename)
                
                lzw_comp.compress_to_file(text_content, lzw_out_path)
                
                lzw_time = (time.time() - start_time) * 1000 # ms
                lzw_size = os.path.getsize(lzw_out_path)

                comparison_data = {
                    'huffman': {
                        'size': format_size(huff_size),
                        'time': f"{huff_time:.4f} ms",
                        'raw_size': huff_size,
                        'filename': huff_out_filename
                    },
                    'lzw': {
                        'size': format_size(lzw_size),
                        'time': f"{lzw_time:.4f} ms",
                        'raw_size': lzw_size,
                        'filename': lzw_out_filename
                    }
                }
                
                winner = "Huffman" if huff_size < lzw_size else "LZW"

                return render_template('result.html',
                                       action='Algorithm Comparison',
                                       filename=file.filename,
                                       original_size=format_size(original_size),
                                       final_size="N/A",
                                       difference=f"Winner: {winner}",
                                       comparison_data=comparison_data)

            except Exception as e:
                flash(f"Error during comparison: {str(e)}")
                return redirect(request.url)

    # --- NEW: Pass recent items to template ---
    recent_items = recent_files_cache.get_recent_items()
    return render_template('index.html', recent_files=recent_items)

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(PROCESSED_FOLDER, filename, as_attachment=True)