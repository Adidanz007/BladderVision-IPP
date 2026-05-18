"""
ENHANCEMENT MODULE
===================
Handles image contrast enhancement and quality improvement.

Functions:
    - histogram_equalization(): Standard histogram equalization
    - clahe_enhancement(): Adaptive histogram equalization
    - apply_brightness_contrast(): Manual brightness/contrast adjustment
"""

import cv2
import numpy as np


def histogram_equalization(image):
    """
    Apply standard histogram equalization.

    Args:
        image (ndarray): Input grayscale image

    Returns:
        ndarray: Enhanced image

    Algorithm:
        1. Compute histogram of image (pixel intensity distribution)
        2. Compute cumulative distribution function (CDF)
        3. Normalize CDF to full intensity range (0-255)
        4. Map original pixel values using the normalized CDF
        5. This spreads pixel values across full range, increasing contrast

    Note:
        - Good for global contrast enhancement
        - May cause noise amplification
        - cv2.equalizeHist() uses 256 levels
    """
    if image is None:
        return None

    # cv2.equalizeHist() applies histogram equalization
    # It redistributes pixel values evenly across intensity range
    enhanced = cv2.equalizeHist(image)

    print("[OK] Histogram Equalization applied")
    print(f"  Original - Min: {image.min()}, Max: {image.max()}, Mean: {image.mean():.2f}")
    print(f"  Enhanced - Min: {enhanced.min()}, Max: {enhanced.max()}, Mean: {enhanced.mean():.2f}")

    return enhanced


def clahe_enhancement(image, clip_limit=2.0, tile_size=8):
    """
    Apply CLAHE (Contrast Limited Adaptive Histogram Equalization).

    Args:
        image (ndarray): Input grayscale image
        clip_limit (float): Contrast limit threshold (default: 2.0)
        tile_size (int): Size of tiles for local equalization (default: 8)

    Returns:
        ndarray: Enhanced image

    Algorithm:
        1. Divide image into small tiles (grid)
        2. Apply histogram equalization to each tile independently
        3. Clip histogram at clip_limit to prevent noise amplification
        4. Bilinearly interpolate tile boundaries for smooth transitions
        5. Result: Local enhancement while controlling contrast

    Advantages:
        - Preserves local contrast
        - Reduces noise amplification
        - Better for medical images
        - Helps reveal subtle details

    Note:
        - clip_limit: Higher = more contrast but more noise
        - tile_size: Larger = more global effect, smaller = more local
        - For ultrasound: Use moderate values (2-3 for clip_limit)
    """
    if image is None:
        return None

    # Create CLAHE object
    # cv2.createCLAHE(clipLimit, tileGridSize)
    # clipLimit: Contrast limit for localized changes
    # tileGridSize: Number of tiles in each dimension
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_size, tile_size))

    # Apply CLAHE
    enhanced = clahe.apply(image)

    print(f"[OK] CLAHE Enhancement applied")
    print(f"  Clip Limit: {clip_limit}, Tile Size: {tile_size}x{tile_size}")
    print(f"  Original - Min: {image.min()}, Max: {image.max()}, Mean: {image.mean():.2f}")
    print(f"  Enhanced - Min: {enhanced.min()}, Max: {enhanced.max()}, Mean: {enhanced.mean():.2f}")

    return enhanced


def apply_brightness_contrast(image, brightness=0, contrast=1.0):
    """
    Adjust brightness and contrast manually.

    Args:
        image (ndarray): Input image
        brightness (int): Brightness adjustment (-100 to 100)
        contrast (float): Contrast multiplier (0.5 to 3.0)

    Returns:
        ndarray: Adjusted image

    Formula:
        new_pixel = contrast * (pixel + brightness)

    Note:
        - Brightness: shifts all pixel values up or down
        - Contrast: multiplies pixel deviations from mean
        - Used for fine-tuning after histogram operations
    """
    if image is None:
        return None

    # Convert to float for processing
    adjusted = np.float32(image) / 255.0

    # Apply contrast first (multiply)
    adjusted = adjusted * contrast

    # Then apply brightness (add)
    adjusted = adjusted + (brightness / 255.0)

    # Clip values to valid range [0, 1]
    adjusted = np.clip(adjusted, 0, 1)

    # Convert back to uint8
    adjusted = (adjusted * 255).astype(np.uint8)

    print(f"[OK] Brightness-Contrast adjustment applied")
    print(f"  Brightness: {brightness}, Contrast: {contrast}")

    return adjusted


def compare_enhancement_methods(image):
    """
    Compare different enhancement methods side by side.

    Args:
        image (ndarray): Input grayscale image

    Returns:
        dict: Dictionary with different enhancement results
    """
    if image is None:
        return None

    results = {
        'original': image,
        'histogram_eq': histogram_equalization(image.copy()),
        'clahe': clahe_enhancement(image.copy(), clip_limit=2.0, tile_size=8),
        'clahe_strong': clahe_enhancement(image.copy(), clip_limit=3.0, tile_size=4),
    }

    print("\n[OK] Enhancement comparison completed")
    return results


def adaptive_thresholding(image, block_size=11, c=2):
    """
    Apply adaptive thresholding (better for varying illumination).

    Args:
        image (ndarray): Input grayscale image
        block_size (int): Size of neighborhood area (must be odd)
        c (int): Constant subtracted from mean

    Returns:
        ndarray: Binary image

    Algorithm:
        - For each pixel: Compare with mean of neighborhood
        - If pixel > (neighborhood_mean - c), set to 255, else 0
        - Good for images with varying illumination
        - Better than global thresholding for ultrasound
    """
    if image is None:
        return None

    if block_size % 2 == 0:
        block_size += 1

    # cv2.adaptiveThreshold() applies adaptive thresholding
    # ADAPTIVE_THRESH_MEAN_C: threshold = mean of neighborhood - c
    # ADAPTIVE_THRESH_GAUSSIAN_C: threshold = gaussian-weighted sum - c
    adaptive_thresh = cv2.adaptiveThreshold(
        image,
        255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY,
        block_size,
        c
    )

    print(f"[OK] Adaptive Thresholding applied (block_size={block_size}, c={c})")
    return adaptive_thresh
