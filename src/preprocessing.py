"""
PREPROCESSING MODULE
=====================
Handles image loading, resizing, and grayscale conversion
for ultrasound bladder image processing.

Functions:
    - load_image(): Load image from file
    - resize_image(): Uniformly resize image
    - convert_to_grayscale(): Convert BGR to grayscale
"""

import cv2
import numpy as np
from pathlib import Path
import os


def load_image(image_path):
    """
    Load image from file path.

    Args:
        image_path (str): Path to image file

    Returns:
        ndarray: Loaded image in BGR format or None if failed

    Note:
        cv2.imread() loads images in BGR format (not RGB)
    """
    if not os.path.exists(image_path):
        print(f"Error: Image file not found at {image_path}")
        return None

    image = cv2.imread(image_path)

    if image is None:
        print(f"Error: Could not load image from {image_path}")
        return None

    print("[OK] Image loaded successfully: {}".format(image_path))
    print("  Shape: {}, Size: {}".format(image.shape, image.size))
    return image


def resize_image(image, width=512, height=512):
    """
    Resize image to uniform dimensions.

    Args:
        image (ndarray): Input image
        width (int): Target width (default: 512)
        height (int): Target height (default: 512)

    Returns:
        ndarray: Resized image

    Note:
        Uniform resizing helps in consistent processing.
        cv2.INTER_LINEAR is suitable for general image resizing.
    """
    if image is None:
        return None

    resized = cv2.resize(image, (width, height), interpolation=cv2.INTER_LINEAR)
    print("[OK] Image resized to: {}x{}".format(width, height))
    return resized


def convert_to_grayscale(image):
    """
    Convert BGR image to grayscale.

    Args:
        image (ndarray): Input image in BGR format

    Returns:
        ndarray: Grayscale image (single channel)

    Note:
        cv2.cvtColor() converts color space.
        cv2.COLOR_BGR2GRAY formula: Gray = 0.299*B + 0.587*G + 0.114*R
    """
    if image is None:
        return None

    if len(image.shape) == 2:
        print("[OK] Image is already grayscale")
        return image

    grayscale = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    print(f"[OK] Image converted to grayscale. Shape: {grayscale.shape}")
    return grayscale


def remove_noise(image, method='median', kernel_size=5):
    """
    Remove noise from image using blur filters.

    Args:
        image (ndarray): Input grayscale image
        method (str): 'median' or 'gaussian'
        kernel_size (int): Size of kernel (must be odd)

    Returns:
        ndarray: Denoised image

    Note:
        - Median Filter: Good for salt-and-pepper noise, preserves edges
        - Gaussian Blur: Smooth blur, reduces high-frequency noise
        Ultrasound images typically have speckle noise - median is better.
    """
    if image is None:
        return None

    if kernel_size % 2 == 0:
        kernel_size += 1

    if method.lower() == 'median':
        # cv2.medianBlur() applies median filter
        # Good for speckle noise in ultrasound images
        denoised = cv2.medianBlur(image, kernel_size)
        print(f"[OK] Median filter applied (kernel: {kernel_size}x{kernel_size})")

    elif method.lower() == 'gaussian':
        # cv2.GaussianBlur() applies Gaussian kernel
        # Smooths the image by convolving with Gaussian kernel
        denoised = cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)
        print(f"[OK] Gaussian blur applied (kernel: {kernel_size}x{kernel_size})")

    else:
        print(f"Unknown method: {method}. Using median filter.")
        denoised = cv2.medianBlur(image, kernel_size)

    return denoised


def load_sample_ultrasound_image(size=(512, 512)):
    """
    Create a synthetic ultrasound-like image for testing.
    Useful when real dataset is not available.

    Args:
        size (tuple): Image dimensions

    Returns:
        ndarray: Synthetic ultrasound image
    """
    height, width = size
    image = np.zeros((height, width), dtype=np.uint8)

    # Add tissue-like background (speckle noise)
    noise = np.random.normal(80, 20, (height, width))
    image = np.clip(noise, 0, 255).astype(np.uint8)

    # Add a simulated stone (bright region)
    cv2.circle(image, (width//3, height//2), 40, 200, -1)

    # Add infected region (medium-bright)
    cv2.ellipse(image, (2*width//3, height//2), (50, 35), 45, 0, 360, 150, -1)

    # Add ultrasound artifacts
    cv2.circle(image, (width//2, height//3), 30, 120, -1)

    return image
