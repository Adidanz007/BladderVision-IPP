"""
MAIN EXECUTION MODULE
======================
Orchestrates the complete bladder stone/infection detection pipeline.

This module combines all processing stages and creates output visualizations.
"""

import cv2
import numpy as np
import os
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from preprocessing import (load_image, resize_image, convert_to_grayscale,
                          remove_noise, load_sample_ultrasound_image)
from enhancement import (histogram_equalization, clahe_enhancement,
                        compare_enhancement_methods)
from segmentation import (otsu_thresholding, morphological_opening,
                         morphological_closing, apply_segmentation_pipeline)
from detection import (canny_edge_detection, detect_contours,
                      filter_contours_by_area, analyze_suspicious_regions,
                      draw_detections, create_heatmap, calculate_infection_percentage)
from visualization import (create_pipeline_grid, compare_images_2x2,
                          create_enhancement_comparison, create_denoising_comparison,
                          create_segmentation_comparison, display_contour_info,
                          save_figure, create_final_report_figure, display_heatmap)


class BladderImageProcessor:
    """
    Main class for bladder ultrasound image processing pipeline.

    Attributes:
        image_path (str): Path to input image
        output_dir (str): Directory for output files
    """

    def __init__(self, image_path=None, output_dir='outputs'):
        """
        Initialize processor.

        Args:
            image_path (str): Path to image file (optional, will use sample if None)
            output_dir (str): Output directory
        """
        self.image_path = image_path
        self.output_dir = output_dir
        self.results = {}

        # Create output directory if not exists
        os.makedirs(output_dir, exist_ok=True)

        print("\n" + "="*70)
        print("BLADDER STONE/INFECTION DETECTION SYSTEM INITIALIZED")
        print("="*70 + "\n")

    def load_input_image(self):
        """
        Load input image or create synthetic sample.

        Returns:
            ndarray: Loaded image
        """
        print("[STEP 1] Loading Input Image...")
        print("-" * 70)

        if self.image_path and os.path.exists(self.image_path):
            image = load_image(self.image_path)
        else:
            print("Creating synthetic ultrasound sample image...")
            image = load_sample_ultrasound_image(size=(512, 512))

        self.results['original'] = image
        return image

    def preprocess(self, image):
        """
        Preprocess image: resize and convert to grayscale.

        Args:
            image (ndarray): Input image

        Returns:
            ndarray: Preprocessed image
        """
        print("\n[STEP 2] Preprocessing...")
        print("-" * 70)

        # Resize
        image = resize_image(image, width=512, height=512)

        # Convert to grayscale
        image = convert_to_grayscale(image)

        self.results['grayscale'] = image
        return image

    def denoise(self, image):
        """
        Remove noise using median and Gaussian filters.

        Args:
            image (ndarray): Input image

        Returns:
            ndarray: Denoised image
        """
        print("\n[STEP 3] Noise Removal...")
        print("-" * 70)

        # Apply both methods for comparison
        gaussian = remove_noise(image, method='gaussian', kernel_size=5)
        median = remove_noise(image, method='median', kernel_size=5)

        # Use median as it's better for ultrasound speckle noise
        self.results['denoised_gaussian'] = gaussian
        self.results['denoised_median'] = median
        self.results['denoised'] = median

        return median

    def enhance(self, image):
        """
        Enhance image contrast.

        Args:
            image (ndarray): Input image

        Returns:
            ndarray: Enhanced image
        """
        print("\n[STEP 4] Contrast Enhancement...")
        print("-" * 70)

        # Compare enhancement methods
        results = compare_enhancement_methods(image)

        self.results['enhanced_histogram'] = results['histogram_eq']
        self.results['enhanced_clahe'] = results['clahe']
        self.results['enhanced_clahe_strong'] = results['clahe_strong']

        # Use standard CLAHE as primary enhancement
        self.results['enhanced'] = results['clahe']

        return results['clahe']

    def edge_detection(self, image):
        """
        Detect edges using Canny algorithm.

        Args:
            image (ndarray): Input image

        Returns:
            ndarray: Edge image
        """
        print("\n[STEP 5] Edge Detection...")
        print("-" * 70)

        edges = canny_edge_detection(image, threshold1=50, threshold2=150)
        self.results['edges'] = edges

        return edges

    def segment(self, image):
        """
        Segment image using thresholding and morphological operations.

        Args:
            image (ndarray): Input image

        Returns:
            ndarray: Segmented image
        """
        print("\n[STEP 6] Segmentation...")
        print("-" * 70)

        # Apply segmentation pipeline
        results = apply_segmentation_pipeline(image, method='otsu')

        self.results['binary'] = results['binary']
        self.results['opened'] = results['opened']
        self.results['segmented'] = results['closed']

        return results['closed']

    def detect_regions(self, segmented_image, original_image):
        """
        Detect and analyze suspicious regions.

        Args:
            segmented_image (ndarray): Binary segmented image
            original_image (ndarray): Original image for reference

        Returns:
            tuple: (contours, regions, detected_image)
        """
        print("\n[STEP 7] Region Detection & Analysis...")
        print("-" * 70)

        # Detect contours
        contours = detect_contours(segmented_image)

        # Filter by area
        min_area = 50
        max_area = 100000
        contours_filtered = filter_contours_by_area(contours, min_area, max_area)

        # Analyze regions
        regions = analyze_suspicious_regions(segmented_image, contours_filtered, min_area)

        # Draw detections
        detected = draw_detections(self.results['grayscale'], contours_filtered, regions)

        self.results['contours'] = contours_filtered
        self.results['regions'] = regions
        self.results['detected'] = detected

        return contours_filtered, regions, detected

    def create_heatmap(self, segmented_image, contours, regions):
        """
        Create infection heatmap.

        Args:
            segmented_image (ndarray): Binary segmented image
            contours (list): Detected contours
            regions (list): Region information

        Returns:
            ndarray: Heatmap image
        """
        print("\n[STEP 8] Creating Heatmap...")
        print("-" * 70)

        heatmap = create_heatmap(segmented_image, contours, regions)
        self.results['heatmap'] = heatmap

        return heatmap

    def analyze_infection(self, binary_segmented):
        """
        Calculate infection percentage.

        Args:
            binary_segmented (ndarray): Binary segmented image

        Returns:
            float: Infection percentage
        """
        print("\n[STEP 9] Infection Analysis...")
        print("-" * 70)

        percentage = calculate_infection_percentage(binary_segmented)
        self.results['infection_percentage'] = percentage

        return percentage

    def generate_visualizations(self):
        """
        Generate all visualization figures and save them.
        """
        print("\n[STEP 10] Generating Visualizations...")
        print("-" * 70)

        # Complete pipeline grid (7 stages)
        fig_pipeline = create_pipeline_grid(
            self.results.get('original'),
            self.results.get('denoised'),
            self.results.get('enhanced'),
            self.results.get('edges'),
            self.results.get('binary'),
            self.results.get('segmented'),
            self.results.get('detected'),
            main_title="Complete Bladder Image Processing Pipeline"
        )
        save_figure(fig_pipeline, os.path.join(self.output_dir, '01_complete_pipeline.png'))

        # Denoising comparison
        if all(k in self.results for k in ['grayscale', 'denoised_gaussian', 'denoised_median']):
            fig_denoise = create_denoising_comparison(
                self.results['grayscale'],
                self.results['denoised_gaussian'],
                self.results['denoised_median']
            )
            save_figure(fig_denoise, os.path.join(self.output_dir, '02_denoising_comparison.png'))

        # Enhancement comparison
        if all(k in self.results for k in ['denoised', 'enhanced_histogram', 'enhanced_clahe', 'enhanced_clahe_strong']):
            fig_enhance = create_enhancement_comparison(
                self.results['denoised'],
                self.results['enhanced_histogram'],
                self.results['enhanced_clahe'],
                self.results['enhanced_clahe_strong']
            )
            save_figure(fig_enhance, os.path.join(self.output_dir, '03_enhancement_comparison.png'))

        # Segmentation comparison
        if all(k in self.results for k in ['binary', 'opened', 'segmented', 'detected']):
            fig_segment = create_segmentation_comparison(
                self.results['binary'],
                self.results['opened'],
                self.results['segmented'],
                self.results['detected']
            )
            save_figure(fig_segment, os.path.join(self.output_dir, '04_segmentation_stages.png'))

        # Heatmap
        if 'heatmap' in self.results and self.results['heatmap'] is not None:
            fig_heatmap = display_heatmap(
                self.results['heatmap'],
                title="Infection Region Intensity Heatmap"
            )
            save_figure(fig_heatmap, os.path.join(self.output_dir, '05_infection_heatmap.png'))

        # Final report
        if 'detected' in self.results and 'regions' in self.results:
            fig_report = create_final_report_figure(
                self.results['original'],
                self.results['detected'],
                self.results['regions']
            )
            save_figure(fig_report, os.path.join(self.output_dir, '06_final_report.png'))

        print("\n[OK] All visualizations generated and saved")

    def save_individual_results(self):
        """
        Save individual processing stage results as images.
        """
        print("\n[STEP 11] Saving Individual Results...")
        print("-" * 70)

        key_results = {
            '01_original.png': 'original',
            '02_grayscale.png': 'grayscale',
            '03_denoised_median.png': 'denoised_median',
            '04_enhanced_clahe.png': 'enhanced_clahe',
            '05_edges_canny.png': 'edges',
            '06_binary_otsu.png': 'binary',
            '07_segmented_final.png': 'segmented',
            '08_detected_regions.png': 'detected',
            '09_heatmap.png': 'heatmap'
        }

        for filename, key in key_results.items():
            if key in self.results:
                image = self.results[key]
                if image is not None:
                    output_path = os.path.join(self.output_dir, f'stages_{filename}')
                    cv2.imwrite(output_path, image)
                    print(f"[OK] Saved: {filename}")

    def generate_text_report(self):
        """
        Generate text report of analysis results.
        """
        print("\n[STEP 12] Generating Text Report...")
        print("-" * 70)

        report_path = os.path.join(self.output_dir, 'analysis_report.txt')

        with open(report_path, 'w') as f:
            f.write("="*70 + "\n")
            f.write("BLADDER STONE/INFECTION DETECTION ANALYSIS REPORT\n")
            f.write("="*70 + "\n\n")

            # Image properties
            if 'original' in self.results:
                f.write("IMAGE PROPERTIES:\n")
                f.write(f"  Original Size: {self.results['original'].shape}\n")
                f.write(f"  Input Image Path: {self.image_path}\n\n")

            # Processing results
            f.write("PROCESSING RESULTS:\n")

            if 'infection_percentage' in self.results:
                f.write(f"  Infection Percentage: {self.results['infection_percentage']:.2f}%\n")

            if 'regions' in self.results:
                regions = self.results['regions']
                f.write(f"  Total Regions Detected: {len(regions)}\n")

                if regions:
                    total_area = sum(r['area'] for r in regions)
                    avg_area = total_area / len(regions)
                    max_area = max(r['area'] for r in regions)
                    min_area = min(r['area'] for r in regions)

                    f.write(f"  Total Infected Area: {total_area:.0f} pixels\n")
                    f.write(f"  Average Region Area: {avg_area:.0f} pixels\n")
                    f.write(f"  Largest Region: {max_area:.0f} pixels\n")
                    f.write(f"  Smallest Region: {min_area:.0f} pixels\n\n")

                    f.write("DETAILED REGION ANALYSIS:\n")
                    for idx, region in enumerate(sorted(regions, key=lambda r: r['area'], reverse=True)):
                        f.write(f"\n  Region {idx+1}:\n")
                        f.write(f"    Area: {region['area']:.0f} pixels\n")
                        f.write(f"    Perimeter: {region['perimeter']:.2f} pixels\n")
                        f.write(f"    Circularity: {region['circularity']:.4f}\n")
                        f.write(f"    Centroid: {region['centroid']}\n")
                        f.write(f"    Bounding Box: {region['bbox']}\n")

            f.write("\n" + "="*70 + "\n")
            f.write("OUTPUT FILES GENERATED:\n")
            f.write("="*70 + "\n")
            f.write("  - 01_complete_pipeline.png: All processing stages\n")
            f.write("  - 02_denoising_comparison.png: Gaussian vs Median\n")
            f.write("  - 03_enhancement_comparison.png: Different enhancement methods\n")
            f.write("  - 04_segmentation_stages.png: Segmentation process\n")
            f.write("  - 05_infection_heatmap.png: Intensity heatmap\n")
            f.write("  - 06_final_report.png: Summary report\n")
            f.write("  - stages_*.png: Individual stage results\n")
            f.write("  - analysis_report.txt: This report\n")

        print(f"[OK] Report saved: {report_path}")

    def process_image(self):
        """
        Execute complete image processing pipeline.
        """
        try:
            # Load image
            original = self.load_input_image()
            if original is None:
                print("Error: Could not load image")
                return

            # Preprocessing
            grayscale = self.preprocess(original)

            # Denoising
            denoised = self.denoise(grayscale)

            # Enhancement
            enhanced = self.enhance(denoised)

            # Edge detection
            edges = self.edge_detection(enhanced)

            # Segmentation
            segmented = self.segment(enhanced)

            # Region detection
            contours, regions, detected = self.detect_regions(segmented, self.results['grayscale'])

            # Heatmap
            heatmap = self.create_heatmap(segmented, contours, regions)

            # Infection analysis
            infection_pct = self.analyze_infection(self.results['binary'])

            # Generate visualizations
            self.generate_visualizations()

            # Save results
            self.save_individual_results()

            # Generate report
            self.generate_text_report()

            # Display summary
            self.print_summary(regions, infection_pct)

            print("\n" + "="*70)
            print("PROCESSING COMPLETE!")
            print(f"Results saved to: {os.path.abspath(self.output_dir)}")
            print("="*70 + "\n")

            return True

        except Exception as e:
            print(f"\nError during processing: {e}")
            import traceback
            traceback.print_exc()
            return False

    def print_summary(self, regions, infection_pct):
        """
        Print processing summary.

        Args:
            regions (list): Detected regions
            infection_pct (float): Infection percentage
        """
        print("\n" + "="*70)
        print("PROCESSING SUMMARY")
        print("="*70)
        print(f"Regions Detected: {len(regions)}")
        print(f"Infection Percentage: {infection_pct:.2f}%")

        if regions:
            display_contour_info(regions)

        print("="*70 + "\n")


def main():
    """
    Main entry point.
    """
    # Example usage
    print("\n" + "#"*70)
    print("# BLADDER STONE/INFECTION DETECTION SYSTEM")
    print("# Using Classical Image Processing Techniques")
    print("#"*70 + "\n")

    # Check for dataset images
    dataset_dir = 'dataset/bladder_images'
    image_path = None

    if os.path.exists(dataset_dir):
        images = [f for f in os.listdir(dataset_dir) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
        if images:
            image_path = os.path.join(dataset_dir, images[0])
            print(f"Found image in dataset: {image_path}\n")

    # Create processor
    processor = BladderImageProcessor(image_path=image_path, output_dir='outputs')

    # Process image
    success = processor.process_image()

    if success:
        print("[OK] Image processing successful!")
    else:
        print("[ERR] Image processing failed!")


if __name__ == '__main__':
    main()
