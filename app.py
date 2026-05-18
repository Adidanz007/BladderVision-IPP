"""
FLASK WEB APPLICATION
======================
Bladder Stone/Infection Detection System - Web Interface

This integrates the existing image processing pipeline with a modern web interface.
All original IPP algorithms remain unchanged in src/ modules.
"""

from flask import Flask, render_template, request, jsonify, send_file
import cv2
import numpy as np
import os
import io
import base64
from datetime import datetime
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import all processing modules (UNCHANGED)
from preprocessing import (load_image, resize_image, convert_to_grayscale,
                          remove_noise, load_sample_ultrasound_image)
from enhancement import (histogram_equalization, clahe_enhancement,
                        compare_enhancement_methods)
from segmentation import (otsu_thresholding, morphological_opening,
                         morphological_closing, apply_segmentation_pipeline)
from detection import (canny_edge_detection, detect_contours,
                      filter_contours_by_area, analyze_suspicious_regions,
                      draw_detections, create_heatmap, calculate_infection_percentage)

# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB max file size
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['RESULTS_FOLDER'] = 'static/results'

# Create folders if they don't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULTS_FOLDER'], exist_ok=True)


def image_to_base64(image):
    """
    Convert OpenCV image to base64 string for web display.

    Args:
        image (ndarray): OpenCV image

    Returns:
        str: Base64 encoded image
    """
    if image is None:
        return None

    # Convert BGR to RGB for color images
    if len(image.shape) == 3 and image.shape[2] == 3:
        image_display = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    else:
        # Convert grayscale to RGB for consistent display
        image_display = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)

    # Encode to PNG
    _, buffer = cv2.imencode('.png', image_display)
    img_str = base64.b64encode(buffer).decode()
    return f"data:image/png;base64,{img_str}"


def process_image_pipeline(image_path):
    """
    Execute complete image processing pipeline.
    Returns all processing stages and analysis results.

    Args:
        image_path (str): Path to uploaded image

    Returns:
        dict: Processing results with all stages
    """
    try:
        print(f"[Web App] Processing image: {image_path}")

        # Load image
        original = cv2.imread(image_path)
        if original is None:
            print("ERROR: Could not load image")
            return None

        # Preprocess
        original = resize_image(original, width=512, height=512)
        grayscale = convert_to_grayscale(original)

        # Denoise
        gaussian = remove_noise(grayscale, method='gaussian', kernel_size=5)
        median = remove_noise(grayscale, method='median', kernel_size=5)
        denoised = median

        # Enhancement
        results_enhance = compare_enhancement_methods(denoised)
        enhanced_histogram = results_enhance['histogram_eq']
        enhanced_clahe = results_enhance['clahe']
        enhanced = enhanced_clahe

        # Edge Detection
        edges = canny_edge_detection(enhanced, threshold1=50, threshold2=150)

        # Segmentation
        results_seg = apply_segmentation_pipeline(enhanced, method='otsu')
        binary = results_seg['binary']
        opened = results_seg['opened']
        segmented = results_seg['closed']

        # Detection
        contours = detect_contours(segmented)
        contours_filtered = filter_contours_by_area(contours, min_area=50, max_area=100000)
        regions = analyze_suspicious_regions(segmented, contours_filtered, min_area=50)
        detected = draw_detections(grayscale, contours_filtered, regions)

        # Heatmap
        heatmap = create_heatmap(segmented, contours_filtered, regions)

        # Analysis
        infection_pct = calculate_infection_percentage(binary)

        # Prepare results dictionary
        results = {
            'original': original,
            'grayscale': grayscale,
            'denoised': denoised,
            'enhanced': enhanced,
            'edges': edges,
            'binary': binary,
            'segmented': segmented,
            'detected': detected,
            'heatmap': heatmap,
            'regions': regions,
            'contours': contours_filtered,
            'infection_percentage': infection_pct,
            'num_regions': len(regions),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        print("[Web App] Processing completed successfully")
        return results

    except Exception as e:
        print(f"[Web App] Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


@app.route('/')
def index():
    """
    Main page - display upload interface and results.
    """
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_image():
    """
    Handle image upload and process it.
    """
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        # Check if file has filename
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Check file type
        allowed_extensions = {'jpg', 'jpeg', 'png', 'bmp', 'tiff'}
        if '.' not in file.filename or file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
            return jsonify({'error': 'Invalid file type. Allowed: JPG, PNG, JPEG, BMP, TIFF'}), 400

        # Save uploaded file
        filename = f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        print(f"[Web App] File uploaded: {filepath}")

        # Process image
        results = process_image_pipeline(filepath)

        if results is None:
            return jsonify({'error': 'Image processing failed'}), 500

        # Convert all images to base64
        response_data = {
            'success': True,
            'results': {
                'original': image_to_base64(results['original']),
                'grayscale': image_to_base64(results['grayscale']),
                'denoised': image_to_base64(results['denoised']),
                'enhanced': image_to_base64(results['enhanced']),
                'edges': image_to_base64(results['edges']),
                'binary': image_to_base64(results['binary']),
                'segmented': image_to_base64(results['segmented']),
                'detected': image_to_base64(results['detected']),
                'heatmap': image_to_base64(results['heatmap']),
            },
            'analysis': {
                'num_regions': results['num_regions'],
                'infection_percentage': round(results['infection_percentage'], 2),
                'timestamp': results['timestamp']
            }
        }

        # Add region details if available
        if results['regions']:
            response_data['analysis']['regions'] = []
            for idx, region in enumerate(sorted(results['regions'], key=lambda r: r['area'], reverse=True)[:5]):
                response_data['analysis']['regions'].append({
                    'index': idx + 1,
                    'area': round(region['area'], 2),
                    'perimeter': round(region['perimeter'], 2),
                    'circularity': round(region['circularity'], 4)
                })

        print("[Web App] Response prepared successfully")
        return jsonify(response_data), 200

    except Exception as e:
        print(f"[Web App] Upload error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/sample', methods=['GET'])
def get_sample():
    """
    Generate and process sample ultrasound image.
    """
    try:
        print("[Web App] Generating sample image...")

        # Create synthetic sample
        sample_image = load_sample_ultrasound_image(size=(512, 512))

        # Save temporarily
        filename = f"sample_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        cv2.imwrite(filepath, sample_image)

        # Process sample
        results = process_image_pipeline(filepath)

        if results is None:
            return jsonify({'error': 'Sample processing failed'}), 500

        # Convert to base64
        response_data = {
            'success': True,
            'results': {
                'original': image_to_base64(results['original']),
                'grayscale': image_to_base64(results['grayscale']),
                'denoised': image_to_base64(results['denoised']),
                'enhanced': image_to_base64(results['enhanced']),
                'edges': image_to_base64(results['edges']),
                'binary': image_to_base64(results['binary']),
                'segmented': image_to_base64(results['segmented']),
                'detected': image_to_base64(results['detected']),
                'heatmap': image_to_base64(results['heatmap']),
            },
            'analysis': {
                'num_regions': results['num_regions'],
                'infection_percentage': round(results['infection_percentage'], 2),
                'timestamp': results['timestamp'],
                'is_sample': True
            }
        }

        # Add region details
        if results['regions']:
            response_data['analysis']['regions'] = []
            for idx, region in enumerate(sorted(results['regions'], key=lambda r: r['area'], reverse=True)[:5]):
                response_data['analysis']['regions'].append({
                    'index': idx + 1,
                    'area': round(region['area'], 2),
                    'perimeter': round(region['perimeter'], 2),
                    'circularity': round(region['circularity'], 4)
                })

        print("[Web App] Sample image processed successfully")
        return jsonify(response_data), 200

    except Exception as e:
        print(f"[Web App] Sample error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    """
    Health check endpoint.
    """
    return jsonify({'status': 'healthy', 'app': 'Bladder Detection System'}), 200


@app.errorhandler(413)
def too_large(e):
    """
    Handle file too large error.
    """
    return jsonify({'error': 'File too large. Maximum size: 50 MB'}), 413


@app.errorhandler(404)
def not_found(e):
    """
    Handle 404 errors.
    """
    return jsonify({'error': 'Endpoint not found'}), 404


if __name__ == '__main__':
    print("=" * 70)
    print("BLADDER DETECTION SYSTEM - WEB APPLICATION")
    print("=" * 70)
    print("\nFlask server starting...")
    print("Access the application at: http://localhost:5000")
    print("\nFeatures:")
    print("  - Upload bladder ultrasound images")
    print("  - Real-time image processing")
    print("  - Interactive results display")
    print("  - Comprehensive analysis metrics")
    print("\n" + "=" * 70 + "\n")

    # Run Flask development server
    app.run(debug=True, host='0.0.0.0', port=5000)
