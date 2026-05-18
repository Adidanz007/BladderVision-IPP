"""
DETECTION MODULE
=================
Handles edge detection, contour detection, and region analysis.

Functions:
    - canny_edge_detection(): Canny edge detection algorithm
    - detect_contours(): Find and analyze contours
    - analyze_regions(): Calculate region statistics
"""

import cv2
import numpy as np


def canny_edge_detection(image, threshold1=50, threshold2=150):
    """
    Apply Canny edge detection algorithm.

    Args:
        image (ndarray): Input grayscale image
        threshold1 (int): Lower threshold
        threshold2 (int): Upper threshold

    Returns:
        ndarray: Binary edge image

    Algorithm:
        1. Gaussian Blur: Reduce noise
        2. Gradient Computation: Calculate intensity gradients (Sobel)
        3. Non-Maximum Suppression: Thin edges to single pixel width
        4. Double Thresholding: Strong edges, weak edges, non-edges
           - Pixels > threshold2: Strong edges
           - Pixels < threshold1: Non-edges (removed)
           - threshold1 < pixels < threshold2: Weak edges
        5. Edge Tracking by Hysteresis: Keep weak edges connected to strong edges

    Parameters:
        - threshold1: Lower threshold (hysteresis lower bound)
        - threshold2: Upper threshold (hysteresis upper bound)
        - Recommended ratio: threshold2 / threshold1 = 2 or 3

    Advantages:
        - Very effective edge detection
        - Reduces false edges due to noise
        - Single-pixel-wide edges
        - Parameter tuning for specific applications

    Note:
        - Use lower thresholds for faint edges
        - Use higher thresholds for strong edges only
        - For ultrasound: threshold1=50, threshold2=150 is good starting point
    """
    if image is None:
        return None

    # Ensure image is grayscale
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # cv2.Canny() applies Canny edge detection
    edges = cv2.Canny(image, threshold1, threshold2)

    print(f"[OK] Canny Edge Detection applied")
    print(f"  Threshold1: {threshold1}, Threshold2: {threshold2}")
    print(f"  Edge pixels found: {(edges > 0).sum()}")

    return edges


def detect_contours(image, mode=cv2.RETR_TREE, method=cv2.CHAIN_APPROX_SIMPLE):
    """
    Detect contours in binary image.

    Args:
        image (ndarray): Binary image
        mode (int): Contour retrieval mode
        method (int): Contour approximation method

    Returns:
        list: List of contours (each contour is array of (x,y) coordinates)

    Retrieval Modes:
        - cv2.RETR_EXTERNAL: Only extreme outer contours
        - cv2.RETR_LIST: All contours, no hierarchy
        - cv2.RETR_TREE: All contours with full hierarchy
        - cv2.RETR_CCOMP: Contours with 2-level hierarchy

    Approximation Methods:
        - cv2.CHAIN_APPROX_NONE: Store all contour points
        - cv2.CHAIN_APPROX_SIMPLE: Compress contours (save memory)
          Example: 4 points of line segment -> 2 endpoints

    Note:
        - cv2.findContours() finds boundaries of objects
        - Works on binary images
        - Returns list of contours
        - OpenCV 3.x vs 4.x: Different return signatures
    """
    if image is None:
        return []

    # Ensure binary image
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # cv2.findContours() finds all contours in binary image
    # Returns contours and hierarchy
    contours, hierarchy = cv2.findContours(image, mode, method)

    print(f"[OK] Contours detected: {len(contours)} found")
    print(f"  Retrieval mode: {mode}, Approximation method: {method}")

    return contours


def filter_contours_by_area(contours, min_area=100, max_area=None):
    """
    Filter contours by area to remove noise and very large regions.

    Args:
        contours (list): List of contours
        min_area (float): Minimum contour area in pixels
        max_area (float): Maximum contour area in pixels

    Returns:
        list: Filtered contours
    """
    if not contours:
        return []

    filtered = []
    for contour in contours:
        area = cv2.contourArea(contour)

        if area >= min_area:
            if max_area is None or area <= max_area:
                filtered.append(contour)

    print(f"[OK] Contours filtered by area")
    print(f"  Min area: {min_area}, Max area: {max_area}")
    print(f"  Remaining contours: {len(filtered)}")

    return filtered


def get_contour_properties(contour):
    """
    Calculate properties of a single contour.

    Args:
        contour (ndarray): Single contour

    Returns:
        dict: Dictionary with contour properties
    """
    properties = {}

    # cv2.contourArea(): Calculate area enclosed by contour
    properties['area'] = cv2.contourArea(contour)

    # cv2.arcLength(): Calculate perimeter of contour
    # True: closed contour
    properties['perimeter'] = cv2.arcLength(contour, True)

    # Circularity: 4π*area / perimeter²
    # Perfect circle: 1.0, other shapes: < 1.0
    if properties['perimeter'] > 0:
        properties['circularity'] = (
            4 * np.pi * properties['area'] / (properties['perimeter'] ** 2)
        )
    else:
        properties['circularity'] = 0

    # cv2.boundingRect(): Get bounding rectangle
    # Returns (x, y, width, height)
    properties['bbox'] = cv2.boundingRect(contour)

    # cv2.minEnclosingCircle(): Get smallest enclosing circle
    # Returns (center, radius)
    center, radius = cv2.minEnclosingCircle(contour)
    properties['center'] = center
    properties['radius'] = radius

    # cv2.moments(): Calculate image moments for centroid
    # Useful for center of mass calculation
    M = cv2.moments(contour)
    if M['m00'] > 0:
        cx = int(M['m10'] / M['m00'])
        cy = int(M['m01'] / M['m00'])
        properties['centroid'] = (cx, cy)
    else:
        properties['centroid'] = None

    return properties


def analyze_suspicious_regions(image, contours, min_area=100):
    """
    Analyze and extract suspicious regions from image.

    Args:
        image (ndarray): Original or enhanced image
        contours (list): List of contours
        min_area (float): Minimum area threshold

    Returns:
        list: List of dictionaries with region analysis
    """
    if not contours:
        print("No contours to analyze")
        return []

    regions = []

    for idx, contour in enumerate(contours):
        if cv2.contourArea(contour) < min_area:
            continue

        region_info = get_contour_properties(contour)
        region_info['index'] = idx

        regions.append(region_info)

    print(f"[OK] Analyzed {len(regions)} suspicious regions")
    for idx, region in enumerate(regions):
        print(f"  Region {idx+1}: Area={region['area']:.0f}px, "
              f"Circularity={region['circularity']:.3f}")

    return regions


def draw_detections(image, contours, regions=None, color=(0, 255, 0), thickness=2):
    """
    Draw contours and bounding boxes on image.

    Args:
        image (ndarray): Image to draw on
        contours (list): List of contours
        regions (list): Optional list of region info dictionaries
        color (tuple): BGR color for drawing
        thickness (int): Line thickness

    Returns:
        ndarray: Image with drawn contours
    """
    if image is None:
        return None

    # Create a copy to avoid modifying original
    output = image.copy()

    # Convert grayscale to BGR if needed for colored output
    if len(output.shape) == 2:
        output = cv2.cvtColor(output, cv2.COLOR_GRAY2BGR)

    # Draw all contours
    cv2.drawContours(output, contours, -1, color, thickness)

    # Draw bounding boxes if regions provided
    if regions:
        for region in regions:
            x, y, w, h = region['bbox']

            # Draw rectangle
            cv2.rectangle(output, (x, y), (x+w, y+h), (255, 0, 0), 2)

            # Draw center point
            if region['centroid']:
                cx, cy = region['centroid']
                cv2.circle(output, (cx, cy), 5, (0, 0, 255), -1)

    print(f"[OK] Detections drawn on image")
    return output


def create_heatmap(image, contours, regions):
    """
    Create heatmap showing suspicious region intensity.

    Args:
        image (ndarray): Original image
        contours (list): List of contours
        regions (list): List of region info

    Returns:
        ndarray: Heatmap image
    """
    if image is None:
        return None

    # Create heatmap (initially black)
    heatmap = np.zeros_like(image, dtype=np.uint8)

    # For each region, fill with intensity proportional to area
    for region in regions:
        area = region['area']
        # Normalize area to 0-255
        intensity = min(int((area / 5000) * 255), 255)

        # Get the contour index
        idx = region['index']
        cv2.drawContours(heatmap, [contours[idx]], 0, intensity, -1)

    print(f"[OK] Heatmap created from {len(regions)} regions")
    return heatmap


def calculate_infection_percentage(binary_segmented, total_image_area=None):
    """
    Estimate percentage of image showing infection/abnormality.

    Args:
        binary_segmented (ndarray): Binary segmented image
        total_image_area (int): Total image area (optional)

    Returns:
        float: Percentage of infected area
    """
    if binary_segmented is None:
        return 0.0

    # Count white pixels (infected/abnormal regions)
    infected_pixels = (binary_segmented == 255).sum()

    if total_image_area is None:
        total_image_area = binary_segmented.size

    percentage = (infected_pixels / total_image_area) * 100

    print(f"[OK] Infection percentage calculated: {percentage:.2f}%")
    print(f"  Infected pixels: {infected_pixels}, Total pixels: {total_image_area}")

    return percentage
