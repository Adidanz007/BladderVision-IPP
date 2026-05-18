"""
SEGMENTATION MODULE
====================
Handles image segmentation using thresholding and morphological operations.

Functions:
    - binary_thresholding(): Simple threshold-based segmentation
    - otsu_thresholding(): Automatic optimal threshold
    - morphological_operations(): Opening, closing, dilation, erosion
"""

import cv2
import numpy as np


def binary_thresholding(image, threshold_value=127):
    """
    Apply binary thresholding to convert grayscale to binary image.

    Args:
        image (ndarray): Input grayscale image
        threshold_value (int): Threshold value (0-255)

    Returns:
        ndarray: Binary image (0 or 255)

    Algorithm:
        - For each pixel:
          - If pixel > threshold: Set to 255 (white)
          - If pixel <= threshold: Set to 0 (black)

    Note:
        - cv2.threshold() returns (ret, binary_image)
        - ret: actual threshold used
        - Simple but requires manual threshold selection
        - Not ideal for images with varying illumination
    """
    if image is None:
        return None

    # cv2.THRESH_BINARY: pixels > threshold become 255, others become 0
    ret, binary = cv2.threshold(image, threshold_value, 255, cv2.THRESH_BINARY)

    print(f"[OK] Binary Thresholding applied (threshold: {threshold_value})")
    print(f"  Actual threshold: {ret}")
    print(f"  White pixels: {(binary == 255).sum()}, Black pixels: {(binary == 0).sum()}")

    return binary


def otsu_thresholding(image):
    """
    Apply Otsu's automatic thresholding.

    Args:
        image (ndarray): Input grayscale image

    Returns:
        tuple: (threshold_value, binary_image)

    Algorithm:
        1. Calculate histogram of image
        2. For each possible threshold (0-255):
           - Calculate variance of foreground and background
           - Calculate weighted sum of variances
        3. Choose threshold that maximizes between-class variance
        4. Result: Optimal separation of bimodal distribution

    Advantages:
        - Automatic threshold selection
        - No manual parameter tuning
        - Optimal for bimodal histograms
        - Good for medical images with clear object/background separation

    Note:
        - cv2.THRESH_OTSU: Flag for automatic threshold calculation
        - Only works on single-channel (grayscale) images
        - Input value is ignored when cv2.THRESH_OTSU is used
    """
    if image is None:
        return None, None

    # cv2.THRESH_OTSU: automatic threshold calculation
    # Returns (calculated_threshold, binary_image)
    ret, binary = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    print(f"[OK] Otsu Thresholding applied")
    print(f"  Calculated optimal threshold: {ret}")
    print(f"  White pixels: {(binary == 255).sum()}, Black pixels: {(binary == 0).sum()}")

    return ret, binary


def morphological_opening(image, kernel_size=5):
    """
    Apply morphological opening (erosion followed by dilation).

    Args:
        image (ndarray): Input binary image
        kernel_size (int): Size of structuring element

    Returns:
        ndarray: Opened image

    Algorithm:
        1. Erosion: Remove small white objects, shrink boundaries
        2. Dilation: Expand remaining objects back to original size
        3. Result: Removes small noise while preserving object shape

    Use Case:
        - Remove small noise/artifacts
        - Separate touching objects
        - Clean up segmentation
    """
    if image is None:
        return None

    # Create kernel (structuring element)
    # cv2.MORPH_ELLIPSE: Elliptical kernel, more natural than rectangular
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))

    # cv2.morphologyEx() with MORPH_OPEN: Erosion -> Dilation
    opened = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)

    print(f"[OK] Morphological Opening applied (kernel: {kernel_size}x{kernel_size})")
    return opened


def morphological_closing(image, kernel_size=5):
    """
    Apply morphological closing (dilation followed by erosion).

    Args:
        image (ndarray): Input binary image
        kernel_size (int): Size of structuring element

    Returns:
        ndarray: Closed image

    Algorithm:
        1. Dilation: Fill small black holes, expand boundaries
        2. Erosion: Shrink objects back to original size
        3. Result: Fills small holes while preserving object shape

    Use Case:
        - Fill holes within objects
        - Connect nearby objects
        - Smooth boundaries
    """
    if image is None:
        return None

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))

    # cv2.MORPH_CLOSE: Dilation -> Erosion
    closed = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)

    print(f"[OK] Morphological Closing applied (kernel: {kernel_size}x{kernel_size})")
    return closed


def morphological_gradient(image, kernel_size=5):
    """
    Apply morphological gradient (dilation - erosion).

    Args:
        image (ndarray): Input binary image
        kernel_size (int): Size of structuring element

    Returns:
        ndarray: Gradient image (outline of objects)

    Algorithm:
        - Gradient = Dilated_Image - Eroded_Image
        - Highlights object boundaries
        - Useful for edge detection
    """
    if image is None:
        return None

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))

    # cv2.MORPH_GRADIENT: Dilation - Erosion
    gradient = cv2.morphologyEx(image, cv2.MORPH_GRADIENT, kernel)

    print(f"[OK] Morphological Gradient applied (kernel: {kernel_size}x{kernel_size})")
    return gradient


def dilation(image, iterations=1, kernel_size=5):
    """
    Apply dilation operation.

    Args:
        image (ndarray): Input binary image
        iterations (int): Number of dilation iterations
        kernel_size (int): Size of structuring element

    Returns:
        ndarray: Dilated image

    Algorithm:
        - Maximum filter: Output = max value in neighborhood
        - Expands white regions, shrinks black regions
        - Connects nearby objects
        - Fills small holes

    Use Case:
        - Expand regions of interest
        - Connect fragmented segments
        - Close small gaps
    """
    if image is None:
        return None

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))

    # cv2.dilate() applies dilation
    dilated = cv2.dilate(image, kernel, iterations=iterations)

    print(f"[OK] Dilation applied (iterations: {iterations}, kernel: {kernel_size}x{kernel_size})")
    return dilated


def erosion(image, iterations=1, kernel_size=5):
    """
    Apply erosion operation.

    Args:
        image (ndarray): Input binary image
        iterations (int): Number of erosion iterations
        kernel_size (int): Size of structuring element

    Returns:
        ndarray: Eroded image

    Algorithm:
        - Minimum filter: Output = min value in neighborhood
        - Shrinks white regions, expands black regions
        - Removes small objects
        - Separates touching objects

    Use Case:
        - Remove small noise
        - Separate connected objects
        - Shrink regions
    """
    if image is None:
        return None

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))

    # cv2.erode() applies erosion
    eroded = cv2.erode(image, kernel, iterations=iterations)

    print(f"[OK] Erosion applied (iterations: {iterations}, kernel: {kernel_size}x{kernel_size})")
    return eroded


def apply_segmentation_pipeline(image, method='otsu'):
    """
    Apply complete segmentation pipeline.

    Args:
        image (ndarray): Enhanced grayscale image
        method (str): 'otsu' or 'binary'

    Returns:
        dict: Dictionary with segmentation results
    """
    if image is None:
        return None

    results = {}

    if method == 'otsu':
        _, binary = otsu_thresholding(image)
    else:
        binary = binary_thresholding(image, threshold_value=127)

    results['binary'] = binary
    results['opened'] = morphological_opening(binary, kernel_size=5)
    results['closed'] = morphological_closing(results['opened'], kernel_size=5)

    print("\n[OK] Segmentation pipeline completed")
    return results
