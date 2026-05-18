"""
VISUALIZATION MODULE
====================
Handles all visualization and result display using matplotlib and OpenCV.

Functions:
    - display_single_image(): Show single image
    - compare_images(): Side-by-side comparison
    - create_pipeline_grid(): Show complete processing pipeline
    - save_figure(): Save visualization to file
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable


def display_single_image(image, title="Image", cmap='gray'):
    """
    Display single image using matplotlib.

    Args:
        image (ndarray): Image to display
        title (str): Title of the image
        cmap (str): Colormap ('gray', 'jet', 'hot', etc.)
    """
    if image is None:
        print(f"Error: Cannot display None image")
        return

    plt.figure(figsize=(8, 6))

    # Convert BGR to RGB for color images
    if len(image.shape) == 3 and image.shape[2] == 3:
        image_display = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    else:
        image_display = image

    plt.imshow(image_display, cmap=cmap)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.axis('off')
    plt.tight_layout()
    plt.show()


def compare_images_2x2(image1, image2, image3, image4,
                        title1="Image 1", title2="Image 2",
                        title3="Image 3", title4="Image 4",
                        main_title="Image Comparison"):
    """
    Display 4 images in 2x2 grid.

    Args:
        image1-4 (ndarray): Images to display
        title1-4 (str): Titles for each image
        main_title (str): Main title for figure
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    fig.suptitle(main_title, fontsize=16, fontweight='bold')

    images = [image1, image2, image3, image4]
    titles = [title1, title2, title3, title4]
    axes_flat = axes.flatten()

    for idx, (ax, img, title) in enumerate(zip(axes_flat, images, titles)):
        if img is None:
            ax.text(0.5, 0.5, 'No Image', ha='center', va='center')
            ax.set_title(title)
            ax.axis('off')
            continue

        # Convert BGR to RGB
        if len(img.shape) == 3 and img.shape[2] == 3:
            img_display = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            ax.imshow(img_display)
        else:
            ax.imshow(img, cmap='gray')

        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.axis('off')

    plt.tight_layout()
    return fig


def compare_images_horizontal(image1, image2, title1="Original", title2="Processed",
                              main_title="Before & After"):
    """
    Display 2 images side by side.

    Args:
        image1, image2 (ndarray): Images to compare
        title1, title2 (str): Titles
        main_title (str): Main figure title
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle(main_title, fontsize=14, fontweight='bold')

    for idx, (ax, img, title) in enumerate(zip(axes, [image1, image2], [title1, title2])):
        if img is None:
            ax.text(0.5, 0.5, 'No Image', ha='center', va='center')
            ax.set_title(title)
            ax.axis('off')
            continue

        if len(img.shape) == 3 and img.shape[2] == 3:
            img_display = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            ax.imshow(img_display)
        else:
            ax.imshow(img, cmap='gray')

        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.axis('off')

    plt.tight_layout()
    return fig


def create_pipeline_grid(original, denoised, enhanced, edges, binary, segmented, detected, main_title="Complete Processing Pipeline"):
    """
    Create comprehensive pipeline visualization (7 stages).

    Args:
        original (ndarray): Original image
        denoised (ndarray): After denoising
        enhanced (ndarray): After enhancement
        edges (ndarray): Edge detection result
        binary (ndarray): Binary thresholded image
        segmented (ndarray): After morphological operations
        detected (ndarray): Final detection result
        main_title (str): Title for figure

    Returns:
        fig: Matplotlib figure object
    """
    fig = plt.figure(figsize=(20, 12))
    fig.suptitle(main_title, fontsize=18, fontweight='bold', y=0.98)

    gs = gridspec.GridSpec(2, 4, figure=fig, hspace=0.3, wspace=0.3)

    images = [original, denoised, enhanced, edges, binary, segmented, detected]
    titles = ['Original Image',
              'Denoised\n(Median Filter)',
              'Enhanced\n(CLAHE)',
              'Edge Detection\n(Canny)',
              'Binary\n(Thresholding)',
              'Segmented\n(Morphological)',
              'Detected\n(Final Result)']

    # Create 7 subplots in 2x4 grid (last row has 3 items centered)
    for idx, (img, title) in enumerate(zip(images, titles)):
        if idx < 4:
            ax = fig.add_subplot(gs[0, idx])
        else:
            ax = fig.add_subplot(gs[1, idx-3])

        if img is None:
            ax.text(0.5, 0.5, 'Not Available', ha='center', va='center')
        else:
            if len(img.shape) == 3 and img.shape[2] == 3:
                img_display = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                ax.imshow(img_display)
            else:
                ax.imshow(img, cmap='gray')

        ax.set_title(title, fontsize=11, fontweight='bold')
        ax.axis('off')

    return fig


def create_enhancement_comparison(original, histogram_eq, clahe_std, clahe_strong):
    """
    Compare different enhancement methods.

    Args:
        original (ndarray): Original image
        histogram_eq (ndarray): Standard histogram equalization
        clahe_std (ndarray): Standard CLAHE
        clahe_strong (ndarray): Strong CLAHE

    Returns:
        fig: Matplotlib figure
    """
    return compare_images_2x2(
        original, histogram_eq, clahe_std, clahe_strong,
        title1="Original",
        title2="Histogram Equalization",
        title3="CLAHE (Standard)",
        title4="CLAHE (Strong)",
        main_title="Enhancement Methods Comparison"
    )


def create_segmentation_comparison(binary, opened, closed, detected):
    """
    Compare segmentation stages.

    Args:
        binary (ndarray): Binary threshold
        opened (ndarray): After opening
        closed (ndarray): After closing
        detected (ndarray): Final detection

    Returns:
        fig: Matplotlib figure
    """
    return compare_images_2x2(
        binary, opened, closed, detected,
        title1="Binary Thresholding",
        title2="Opening (Clean Noise)",
        title3="Closing (Fill Holes)",
        title4="Detected Regions",
        main_title="Segmentation & Detection Stages"
    )


def create_denoising_comparison(original, gaussian, median):
    """
    Compare noise removal methods.

    Args:
        original (ndarray): Original image
        gaussian (ndarray): Gaussian blur result
        median (ndarray): Median filter result

    Returns:
        fig: Matplotlib figure
    """
    fig = plt.figure(figsize=(15, 5))
    fig.suptitle("Noise Removal Methods Comparison", fontsize=14, fontweight='bold')

    images = [original, gaussian, median]
    titles = ['Original Image', 'Gaussian Blur', 'Median Filter']

    for idx, (img, title) in enumerate(zip(images, titles)):
        ax = fig.add_subplot(1, 3, idx+1)

        if len(img.shape) == 3 and img.shape[2] == 3:
            img_display = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            ax.imshow(img_display)
        else:
            ax.imshow(img, cmap='gray')

        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.axis('off')

    plt.tight_layout()
    return fig


def display_histogram(image, title="Image Histogram"):
    """
    Display histogram of image.

    Args:
        image (ndarray): Input image
        title (str): Title of histogram
    """
    if image is None:
        return

    fig, ax = plt.subplots(figsize=(10, 5))

    if len(image.shape) == 3 and image.shape[2] == 3:
        # Display histogram for each channel
        colors = ('b', 'g', 'r')
        for i, color in enumerate(colors):
            histogram = cv2.calcHist([image], [i], None, [256], [0, 256])
            ax.plot(histogram, color=color, label=f'Channel {i}')
        ax.legend()
    else:
        # Grayscale histogram
        histogram = cv2.calcHist([image], [0], None, [256], [0, 256])
        ax.plot(histogram, color='gray')

    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlabel('Pixel Intensity')
    ax.set_ylabel('Number of Pixels')
    ax.grid(True, alpha=0.3)
    plt.tight_layout()

    return fig


def display_heatmap(heatmap, title="Infection Heatmap"):
    """
    Display heatmap of detected regions.

    Args:
        heatmap (ndarray): Heatmap image
        title (str): Title
    """
    if heatmap is None:
        return

    fig, ax = plt.subplots(figsize=(10, 8))

    # Display with 'hot' colormap (red = high intensity)
    im = ax.imshow(heatmap, cmap='hot')
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.axis('off')

    # Add colorbar
    cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label('Intensity', rotation=270, labelpad=15)

    plt.tight_layout()
    return fig


def save_figure(fig, output_path):
    """
    Save matplotlib figure to file.

    Args:
        fig: Matplotlib figure object
        output_path (str): Path to save figure
    """
    try:
        fig.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"[OK] Figure saved: {output_path}")
    except Exception as e:
        print(f"Error saving figure: {e}")


def display_contour_info(regions):
    """
    Display detailed information about detected regions.

    Args:
        regions (list): List of region dictionaries
    """
    if not regions:
        print("No regions to display")
        return

    print("\n" + "="*70)
    print("DETECTED SUSPICIOUS REGIONS ANALYSIS")
    print("="*70)

    for idx, region in enumerate(regions):
        print(f"\nRegion {idx+1}:")
        print(f"  Area: {region['area']:.0f} pixels")
        print(f"  Perimeter: {region['perimeter']:.2f} pixels")
        print(f"  Circularity: {region['circularity']:.4f}")
        print(f"  Bounding Box: {region['bbox']}")
        print(f"  Center: {region['center']}")
        print(f"  Radius: {region['radius']:.2f}")
        if region['centroid']:
            print(f"  Centroid: {region['centroid']}")

    print("\n" + "="*70)


def create_final_report_figure(original, detected_color, regions):
    """
    Create final professional-looking report figure.

    Args:
        original (ndarray): Original image
        detected_color (ndarray): Detected regions with overlays
        regions (list): Region information

    Returns:
        fig: Matplotlib figure
    """
    fig = plt.figure(figsize=(16, 8))

    # Main detection result
    ax1 = fig.add_subplot(121)
    if len(detected_color.shape) == 3:
        img_display = cv2.cvtColor(detected_color, cv2.COLOR_BGR2RGB)
        ax1.imshow(img_display)
    else:
        ax1.imshow(detected_color, cmap='gray')
    ax1.set_title('Detected Abnormal Regions', fontsize=14, fontweight='bold')
    ax1.axis('off')

    # Statistics panel
    ax2 = fig.add_subplot(122)
    ax2.axis('off')

    # Create text report
    report_text = "BLADDER SCAN ANALYSIS REPORT\n"
    report_text += "=" * 40 + "\n\n"
    report_text += f"Total Regions Detected: {len(regions)}\n\n"

    if regions:
        total_area = sum(r['area'] for r in regions)
        avg_area = total_area / len(regions)
        max_area = max(r['area'] for r in regions)

        report_text += f"Total Infected Area: {total_area:.0f} pixels\n"
        report_text += f"Average Region Area: {avg_area:.0f} pixels\n"
        report_text += f"Largest Region: {max_area:.0f} pixels\n\n"

        report_text += "Top Regions:\n"
        for idx, region in enumerate(sorted(regions, key=lambda r: r['area'], reverse=True)[:3]):
            report_text += f"  {idx+1}. Area: {region['area']:.0f}px\n"
            report_text += f"     Circularity: {region['circularity']:.3f}\n"

    ax2.text(0.1, 0.9, report_text, transform=ax2.transAxes,
            fontfamily='monospace', fontsize=11, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    fig.suptitle('Bladder Stone/Infection Detection Results', fontsize=16, fontweight='bold')
    plt.tight_layout()

    return fig
