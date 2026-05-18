# Bladder Stone/Infection Detection System

## Project Overview

A professional **Image Processing** application built with **Python and OpenCV** for detecting and analyzing bladder abnormalities in ultrasound images. This project uses **classical computer vision techniques** (NOT deep learning) to enhance image quality, detect suspicious regions, and provide quantitative analysis suitable for medical image processing applications.

**Project Type:** College Mini-Project | IPP Subject | Image Processing Fundamentals  
**Academic Level:** Beginner to Intermediate  
**Author:** Image Processing Team  
**Date:** 2024

---

## Key Features

✅ **Image Enhancement**
- Noise removal (Median & Gaussian filters)
- Contrast enhancement (Histogram Equalization & CLAHE)
- Comparison tools for different methods

✅ **Region Detection**
- Edge detection (Canny Algorithm)
- Binary thresholding (Otsu automatic threshold)
- Morphological operations (Opening, Closing, Dilation, Erosion)
- Contour detection and analysis

✅ **Analysis & Visualization**
- Infection area calculation
- Region property extraction (area, perimeter, circularity)
- Multi-stage pipeline visualization
- Heatmap generation
- Comprehensive text reports

✅ **User Interfaces**
- Command-line interface with detailed outputs
- Tkinter GUI with real-time parameter adjustment
- Batch processing support

---

## Project Structure

```
Bladder_Enhancement_System/
│
├── dataset/
│   └── bladder_images/           # Place your ultrasound images here
│       ├── image1.jpg
│       ├── image2.png
│       └── ...
│
├── outputs/                       # Generated results
│   ├── 01_complete_pipeline.png
│   ├── 02_denoising_comparison.png
│   ├── 03_enhancement_comparison.png
│   ├── 04_segmentation_stages.png
│   ├── 05_infection_heatmap.png
│   ├── 06_final_report.png
│   ├── stages_*.png
│   └── analysis_report.txt
│
├── src/
│   ├── __init__.py
│   ├── preprocessing.py           # Image loading, resizing, grayscale conversion
│   ├── enhancement.py             # Histogram eq., CLAHE, brightness/contrast
│   ├── segmentation.py            # Thresholding, morphological operations
│   ├── detection.py               # Edge detection, contour detection, analysis
│   ├── visualization.py           # Matplotlib visualizations and report generation
│   ├── main.py                    # Main processing pipeline
│   └── gui.py                     # Tkinter GUI interface
│
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── INSTALLATION.md                # Installation instructions
└── report/
    └── Project_Report.pdf         # Academic report template
```

---

## Installation

### Prerequisites
- **Python 3.7+**
- **pip** package manager
- **Windows/Linux/Mac**

### Step 1: Clone or Download Project

```bash
# If using git
git clone <repository-url>
cd Bladder_Enhancement_System

# Or extract downloaded ZIP file
```

### Step 2: Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt
```

**Packages installed:**
- `opencv-python`: Image processing
- `numpy`: Numerical computations
- `matplotlib`: Visualization
- `Pillow`: Image manipulation (for GUI)

### Step 3: Prepare Dataset (Optional)

1. Create folder: `dataset/bladder_images/`
2. Place ultrasound images (JPG, PNG, JPEG)
3. Or use built-in sample image generator

---

## Usage Guide

### Method 1: Command Line (Automatic Processing)

```bash
# Navigate to project directory
cd Bladder_Enhancement_System

# Run main pipeline with built-in sample image
python src/main.py

# Or process specific image
python src/main.py --image dataset/bladder_images/sample.jpg
```

**Output:** All results saved to `outputs/` folder

### Method 2: GUI Application (Interactive)

```bash
# Launch Tkinter GUI
python src/gui.py
```

**Features:**
- Load custom images
- Real-time parameter adjustment with sliders
- Live preview
- Export results and reports

### Method 3: Python Script Integration

```python
from src.main import BladderImageProcessor

# Create processor instance
processor = BladderImageProcessor(
    image_path='dataset/bladder_images/sample.jpg',
    output_dir='outputs'
)

# Process image
processor.process_image()

# Access results
regions = processor.results['regions']
infection_pct = processor.results['infection_percentage']
```

---

## Image Processing Pipeline

### Complete 7-Stage Workflow:

```
INPUT IMAGE (Ultrasound)
    ↓
[STAGE 1] PREPROCESSING
├─ Load image
├─ Resize to 512×512
└─ Convert to grayscale
    ↓
[STAGE 2] NOISE REMOVAL
├─ Median Filter (speckle noise)
└─ Gaussian Blur (smoothing)
    ↓
[STAGE 3] CONTRAST ENHANCEMENT
├─ CLAHE (Contrast Limited Adaptive Histogram Equalization)
└─ Histogram Equalization
    ↓
[STAGE 4] EDGE DETECTION
└─ Canny Edge Detection (automatic thresholding)
    ↓
[STAGE 5] THRESHOLDING
├─ Otsu Thresholding (automatic optimal threshold)
└─ Binary Segmentation
    ↓
[STAGE 6] MORPHOLOGICAL OPERATIONS
├─ Opening (remove noise)
├─ Closing (fill holes)
└─ Erosion & Dilation
    ↓
[STAGE 7] REGION DETECTION & ANALYSIS
├─ Contour detection
├─ Bounding box extraction
├─ Property calculation
└─ Heatmap generation
    ↓
OUTPUT: Enhanced image with highlighted abnormal regions
```

---

## Detailed Algorithm Explanations

### 1. **Preprocessing**
- **Grayscale Conversion**: Reduces from 3 channels (BGR) to 1 channel
- **Resizing**: Standardizes all images to 512×512 for consistent processing

### 2. **Noise Removal**

**Median Filter:**
- Replaces each pixel with median value of neighborhood
- Preserves edges while removing salt-and-pepper noise
- Ideal for ultrasound speckle noise
- Formula: `output[x,y] = median(neighborhood)`

**Gaussian Blur:**
- Convolves image with Gaussian kernel
- Smooths image while preserving overall structure
- Formula: `G(x,y) = (1/2πσ²) × e^(-(x²+y²)/2σ²)`

### 3. **Contrast Enhancement**

**Histogram Equalization:**
- Spreads pixel intensity values across full range [0-255]
- Increases contrast globally
- Algorithm:
  1. Compute histogram
  2. Calculate CDF (Cumulative Distribution Function)
  3. Normalize CDF to [0-255]
  4. Map original pixels using normalized CDF

**CLAHE (Contrast Limited Adaptive Histogram Equalization):**
- Divides image into tiles
- Applies histogram equalization to each tile independently
- Clips extreme values to prevent noise amplification
- Bilinearly interpolates tile boundaries
- **Advantages**: Better for medical images, preserves local contrast

### 4. **Edge Detection (Canny Algorithm)**

**5-Step Process:**
1. **Gaussian Blur**: Remove noise
2. **Gradient Computation**: Calculate intensity gradients using Sobel operators
3. **Non-Maximum Suppression**: Thin edges to 1-pixel width
4. **Double Thresholding**: 
   - `pixel > threshold2` → Strong edge
   - `pixel < threshold1` → Remove
   - `threshold1 < pixel < threshold2` → Weak edge (keep if connected)
5. **Edge Tracking by Hysteresis**: Connect weak edges to strong edges

**Thresholds Used:**
- `threshold1 = 50` (lower hysteresis)
- `threshold2 = 150` (upper hysteresis)
- Ratio: 1:3 (recommended)

### 5. **Thresholding**

**Binary Thresholding:**
```
output[x,y] = { 255 if input[x,y] > threshold
              { 0   otherwise
```

**Otsu's Method (Automatic):**
- Calculates optimal threshold without manual parameter
- Maximizes between-class variance
- Separates foreground and background optimally
- Ideal for bimodal distributions
- **Algorithm**: Tests all possible thresholds (0-255) and selects one with maximum variance

### 6. **Morphological Operations**

**Erosion:**
- Minimum filter in neighborhood
- Removes small white objects
- Separates connected objects
- Formula: `output = min(neighborhood)`

**Dilation:**
- Maximum filter in neighborhood
- Fills small holes
- Expands white regions
- Formula: `output = max(neighborhood)`

**Opening (Erosion → Dilation):**
- Removes small noise while preserving object size
- Smooths object boundaries

**Closing (Dilation → Erosion):**
- Fills small holes
- Connects nearby objects
- Smooths boundaries

### 7. **Contour Detection**

**cv2.findContours():**
- Finds all object boundaries in binary image
- Returns list of contours (point sequences)
- Supports multiple retrieval modes:
  - `RETR_EXTERNAL`: Only outer contours
  - `RETR_TREE`: Full hierarchy
  - `RETR_LIST`: All contours

**Region Properties:**
- **Area**: Number of pixels in region
- **Perimeter**: Boundary length
- **Circularity**: Measure of how circular object is (1.0 = perfect circle)
  - Formula: `circularity = 4π×area / perimeter²`
- **Centroid**: Center of mass
- **Bounding Box**: Smallest rectangle enclosing region

---

## Output Files

### Generated Visualizations:

1. **01_complete_pipeline.png**
   - Shows all 7 processing stages side-by-side
   - Comprehensive before/after comparison

2. **02_denoising_comparison.png**
   - Original vs. Gaussian vs. Median filter
   - Evaluate noise removal effectiveness

3. **03_enhancement_comparison.png**
   - Original → Histogram Equalization → CLAHE Standard → CLAHE Strong
   - Compare enhancement methods

4. **04_segmentation_stages.png**
   - Binary → Opening → Closing → Final Detection
   - Show morphological refinement

5. **05_infection_heatmap.png**
   - Color-mapped intensity showing suspicious regions
   - Red = higher intensity (more infection)

6. **06_final_report.png**
   - Professional summary with statistics
   - Top detected regions listed
   - Statistics panel with key metrics

### Text Report: **analysis_report.txt**

Contains:
- Image properties
- Infection percentage
- Number of regions detected
- Area statistics (total, average, min, max)
- Detailed analysis for each region
- Output file list

---

## Parameter Tuning Guide

### For Different Ultrasound Quality:

#### **High-Quality Images (Clear Artifacts):**
```python
denoise_strength = 3  # Minimal noise
clahe_clip_limit = 2.0  # Standard enhancement
canny_threshold1 = 50
canny_threshold2 = 150
```

#### **Noisy Images (Grainy/Speckled):**
```python
denoise_strength = 9  # Strong denoising
clahe_clip_limit = 3.0  # Stronger enhancement
canny_threshold1 = 30  # Lower thresholds for faint edges
canny_threshold2 = 100
```

#### **Sensitive Detection (Don't Miss Abnormalities):**
```python
canny_threshold1 = 30  # Detect faint edges
canny_threshold2 = 100
min_area = 30  # Include small regions
```

#### **Specific Detection (Reduce False Positives):**
```python
canny_threshold1 = 80  # Only strong edges
canny_threshold2 = 200
min_area = 500  # Ignore small noise
```

---

## Examples & Sample Outputs

### Example 1: Clear Bladder Stone
```
Input: Ultrasound with bright stone artifact
Processing:
├─ Denoise: Median filter (kernel=5)
├─ Enhance: CLAHE (clip=2.0, tile=8)
├─ Detect: Canny (50, 150)
└─ Segment: Otsu + Closing

Output:
✓ Regions Detected: 2
✓ Infection Percentage: 12.5%
✓ Largest Region: 15,234 pixels
✓ Circularity: 0.92 (stone-like)
```

### Example 2: Multiple Infections
```
Input: Ultrasound with diffuse infection
Processing: Same pipeline

Output:
✓ Regions Detected: 7
✓ Infection Percentage: 31.2%
✓ Largest Region: 8,456 pixels
✓ Average Circularity: 0.68
```

---

## Advanced Features

### 1. Batch Processing
```python
import os
from src.main import BladderImageProcessor

dataset_dir = 'dataset/bladder_images'
for image_file in os.listdir(dataset_dir):
    processor = BladderImageProcessor(
        image_path=os.path.join(dataset_dir, image_file),
        output_dir=f'outputs/{image_file.split(".")[0]}'
    )
    processor.process_image()
```

### 2. Real-Time Parameter Adjustment (GUI)
- Sliders for live preview
- See results immediately as you adjust parameters
- No need to rerun processing

### 3. Custom Processing Function
```python
from src.preprocessing import load_image, convert_to_grayscale
from src.enhancement import clahe_enhancement
from src.detection import detect_contours, analyze_suspicious_regions

# Custom pipeline
image = load_image('input.jpg')
gray = convert_to_grayscale(image)
enhanced = clahe_enhancement(gray, clip_limit=3.0, tile_size=6)
contours = detect_contours(enhanced)
regions = analyze_suspicious_regions(enhanced, contours)
```

---

## Advantages & Limitations

### ✅ Advantages
- **No Deep Learning Required**: Works on any system (CPU-based)
- **Transparent**: Every step is interpretable and explainable
- **Fast**: Processing completes in seconds
- **Educational**: Perfect for learning image processing concepts
- **Medical-Grade**: Uses standard medical imaging techniques
- **Adjustable**: Fine-tune for different image types
- **Modular**: Each component can be used independently

### ⚠️ Limitations
- **Requires Clear Artifacts**: Works best with distinct abnormalities
- **Manual Parameter Tuning**: May need adjustment per image type
- **Not AI-Based**: Cannot adapt/learn from data
- **Ultrasound-Specific**: Designed for ultrasound, may need tweaking for CT/MRI
- **2D Only**: Works on single images, not 3D volumes
- **Operator-Dependent**: Results depend on ultrasound image quality

---

## Troubleshooting

### Issue: No regions detected
**Solutions:**
- Lower `canny_threshold1` and `canny_threshold2`
- Increase `clahe_clip_limit` for stronger enhancement
- Increase `denoise_strength` if image is too noisy
- Check if image is grayscale and 8-bit

### Issue: Too many false positives
**Solutions:**
- Increase `canny_threshold1` and `canny_threshold2`
- Increase `min_area` to filter small noise
- Decrease `clahe_clip_limit` (may be over-enhancing)

### Issue: Edges not detected properly
**Solutions:**
- Enhance image more (increase CLAHE clip limit)
- Adjust Canny thresholds
- Check if image is grayscale

### Issue: GUI not launching
**Solutions:**
```bash
# Ensure Tkinter is installed
# On Ubuntu/Debian:
sudo apt-get install python3-tk

# On macOS:
brew install python-tk

# Then try again:
python src/gui.py
```

---

## Future Enhancements

🔮 **Planned Features:**
- [ ] GPU acceleration (CUDA/OpenCL)
- [ ] Real-time video processing
- [ ] 3D volume support (CT/MRI stacks)
- [ ] Deep learning model integration (optional)
- [ ] Database storage for patient records
- [ ] Web interface (Flask/Django)
- [ ] Mobile app version
- [ ] Multi-language support
- [ ] Automated report generation (PDF)
- [ ] Cloud deployment

---

## References & Resources

### OpenCV Functions Used:
- `cv2.imread()` - Image loading
- `cv2.resize()` - Image resizing
- `cv2.cvtColor()` - Color space conversion
- `cv2.GaussianBlur()` - Gaussian filtering
- `cv2.medianBlur()` - Median filtering
- `cv2.equalizeHist()` - Histogram equalization
- `cv2.createCLAHE()` - CLAHE enhancement
- `cv2.Canny()` - Canny edge detection
- `cv2.threshold()` - Thresholding
- `cv2.findContours()` - Contour detection
- `cv2.morphologyEx()` - Morphological operations
- `cv2.contourArea()` - Area calculation
- `cv2.drawContours()` - Contour visualization

### Academic References:
1. Gonzalez & Woods - "Digital Image Processing" (4th Edition)
2. Canny, J. (1986) - "A Computational Approach to Edge Detection"
3. Otsu, N. (1979) - "A Threshold Selection Method from Gray-Level Histograms"
4. Zuiderveld, K. (1994) - "Contrast Limited Adaptive Histogram Equalization (CLAHE)"

### Documentation:
- [OpenCV Official Documentation](https://docs.opencv.org/)
- [NumPy Documentation](https://numpy.org/doc/)
- [Matplotlib Documentation](https://matplotlib.org/)

---

## License & Attribution

This project is created for **educational purposes** as part of an IPP (Image Processing and Pattern Recognition) course.

**Citation Format:**
```
Bladder Stone/Infection Detection System using Classical Image Processing
Author: [Your Name]
Course: Image Processing and Pattern Recognition (IPP)
Year: 2024
```

---

## FAQ

**Q: Can I use this for actual medical diagnosis?**  
A: No. This is an educational tool. Always consult medical professionals for diagnosis.

**Q: Do I need a GPU?**  
A: No. Everything runs on CPU. GPU support can be added for batch processing.

**Q: Can I process color images?**  
A: Yes, they're automatically converted to grayscale for processing.

**Q: What image formats are supported?**  
A: JPG, PNG, JPEG, BMP, TIFF (anything OpenCV can read)

**Q: How large can images be?**  
A: Images are automatically resized to 512×512. You can change this in code.

**Q: Is this suitable for coursework submission?**  
A: Yes! It's designed for academic projects with proper documentation.

---

## Contact & Support

For questions or issues:
1. Check troubleshooting section
2. Review code comments
3. Check OpenCV documentation
4. Create GitHub issue with details

---

**Project Status:** ✅ Complete & Production-Ready  
**Last Updated:** 2024  
**Version:** 1.0  

---

## Quick Start (TL;DR)

```bash
# 1. Install
pip install -r requirements.txt

# 2. Run
python src/main.py

# 3. View results
# Check outputs/ folder

# OR use GUI
python src/gui.py
```

**Done!** 🎉
