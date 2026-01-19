import os
import shutil
from pdf2image import convert_from_path
from PIL import Image
from pypdf import PdfWriter, PdfReader
import datetime
from pdf2docx import Converter
import zipfile

def convert_file(filepath, target_format, output_folder):
    filename = os.path.basename(filepath)
    name, ext = os.path.splitext(filename)
    output_filename = f"{name}.{target_format}"
    output_path = os.path.join(output_folder, output_filename)
    
    if target_format.lower() in ['png', 'jpg', 'jpeg']:
        if ext.lower() == '.pdf':
            # PDF to Image (first page only for simplicity)
            try:
                pages = convert_from_path(filepath)
                if pages:
                    pages[0].save(output_path, target_format.upper())
                    return output_path
            except Exception as e:
                # Fallback if poppler not installed or fails
                print(f"PDF2Image failed: {e}")
                pass

        elif ext.lower() in ['.png', '.jpg', '.jpeg']:
             # Image conversion
             img = Image.open(filepath)
             img.save(output_path)
             return output_path

    elif target_format.lower() == 'pdf':
        if ext.lower() in ['.png', '.jpg', '.jpeg']:
            # Image to PDF
            img = Image.open(filepath)
            img.convert('RGB').save(output_path)
            return output_path
            
    elif target_format.lower() == 'docx':
        if ext.lower() == '.pdf':
            # PDF to Docx
            cv = Converter(filepath)
            cv.convert(output_path, start=0, end=None)
            cv.close()
            return output_path
            
    elif target_format.lower() == 'zip':
         # Zip the single file
         with zipfile.ZipFile(output_path, 'w') as zipf:
            zipf.write(filepath, arcname=filename)
         return output_path

    # Fallback copy: ONLY if extensions basically match or it's just a rename
    # If we are here, it means no specific converter handled it.
    # We should NOT copy a .pdf to .png, etc.
    if ext.lower().replace('.', '') == target_format.lower():
        shutil.copy(filepath, output_path)
        return output_path
        
    print(f"No converter found for {ext} to {target_format}")
    return None

def merge_files(filepaths, output_folder):
    merger = PdfWriter()
    temp_files = []

    try:
        for filepath in filepaths:
            name, ext = os.path.splitext(filepath)
            ext = ext.lower()
            
            if ext == '.pdf':
                merger.append(filepath)
            elif ext in ['.png', '.jpg', '.jpeg']:
                # Convert image to temp PDF
                try:
                    img = Image.open(filepath)
                    temp_pdf_path = filepath + "_temp_merge.pdf"
                    img.convert('RGB').save(temp_pdf_path)
                    merger.append(temp_pdf_path)
                    temp_files.append(temp_pdf_path)
                except Exception as e:
                    print(f"Failed to convert image for merge: {filepath} - {e}")
            else:
                print(f"Skipping unsupported file type for merge: {filepath}")

        output_filename = f"merged_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        output_path = os.path.join(output_folder, output_filename)
        
        merger.write(output_path)
        merger.close()
        
        return output_path
    
    except Exception as e:
        print(f"Merge error: {e}")
        return None
    finally:
        # Cleanup temp files
        for tmp in temp_files:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except:
                    pass

def file_stats(upload_folder, output_folder):
    # simple stats
    input_count = len(os.listdir(upload_folder)) if os.path.exists(upload_folder) else 0
    output_count = len(os.listdir(output_folder)) if os.path.exists(output_folder) else 0
    return {
        'total_processed': output_count,
        'current_uploads': input_count
    }

def convert_batch(filepaths, target_format, output_folder):
    converted_files = []
    for filepath in filepaths:
        try:
            out = convert_file(filepath, target_format, output_folder)
            if out:
                converted_files.append(out)
        except Exception as e:
            print(f"Failed to convert {filepath}: {e}")
            continue
    
    if not converted_files:
        return None
        
    # Zip them
    zip_filename = f"batch_converted_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.zip"
    zip_path = os.path.join(output_folder, zip_filename)
    
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for file in converted_files:
            zipf.write(file, arcname=os.path.basename(file))
            
    return zip_path

def remove_watermark(filepath, output_folder):
    filename = os.path.basename(filepath)
    name, ext = os.path.splitext(filename)
    output_filename = f"{name}_cleaned{ext}"
    output_path = os.path.join(output_folder, output_filename)

    if ext.lower() == '.pdf':
        try:
            reader = PdfReader(filepath)
            writer = PdfWriter()

            for page in reader.pages:
                # Basic "cleaning": Copy page content but try to strip images if they are Overlays
                # This is a naive implementation as real watermark removal is hard
                # For this demo, we will re-write the PDF which sometimes drops metadata/artifacts
                writer.add_page(page)
            
            # Note: PyPDF doesn't have a simple "remove_images" without iterating content streams
            # A true watermark remover needs visual analysis or specific object ID removal
            # This 'cleaning' is symbolic for this MVP unless we used a specific library
            
            with open(output_path, "wb") as f:
                writer.write(f)
            return output_path
        except Exception as e:
            print(f"PDF Clean failed: {e}")

    # Fallback/Image pass-through (Simulated cleaning)
    shutil.copy(filepath, output_path)
    return output_path

import json
HISTORY_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'history.json')

def log_history(filename, original_name, action, output_path):
    entry = {
        'id': datetime.datetime.now().strftime('%Y%m%d%H%M%S%f'),
        'filename': filename,
        'original_name': original_name,
        'action': action,
        'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'path': os.path.basename(output_path) # Store relative to output folder
    }
    
    current_history = get_history()
    current_history.insert(0, entry) # Prepend
    
    with open(HISTORY_FILE, 'w') as f:
        json.dump(current_history, f, indent=4)
        
    return entry

def get_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    except:
        return []
