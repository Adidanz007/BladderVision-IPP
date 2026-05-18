# Quick Start Guide

## 30-Second Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Program
```bash
python src/main.py
```

### 3. View Results
Check `outputs/` folder for generated images and reports.

---

## Quick Commands

### Process Sample Image (Automatic)
```bash
python src/main.py
```

### Launch Interactive GUI
```bash
python src/gui.py
```

### Process Your Own Image
```bash
# 1. Place image in: dataset/bladder_images/
# 2. Run: python src/main.py
# Results will be saved to outputs/
```

---

## What Gets Generated?

| File | Description |
|------|-------------|
| `01_complete_pipeline.png` | All 7 processing stages |
| `02_denoising_comparison.png` | Noise removal methods |
| `03_enhancement_comparison.png` | Contrast methods |
| `04_segmentation_stages.png` | Detection steps |
| `05_infection_heatmap.png` | Intensity visualization |
| `06_final_report.png` | Summary with statistics |
| `stages_*.png` | Individual processing results |
| `analysis_report.txt` | Text report with metrics |

---

## GUI Features

**Launch:**
```bash
python src/gui.py
```

**Features:**
- Load custom images
- Adjust parameters with sliders
- Real-time preview
- Save results

**Parameters to Adjust:**
- Denoise Strength (1-15)
- CLAHE Clip Limit (1.0-5.0)
- CLAHE Tile Size (4-16)
- Canny Thresholds
- Morphological Kernel Size

---

## Python API Usage

```python
from src.main import BladderImageProcessor

# Create processor
processor = BladderImageProcessor(
    image_path='dataset/bladder_images/sample.jpg',
    output_dir='outputs'
)

# Process image
processor.process_image()

# Access results
regions = processor.results['regions']
infection_pct = processor.results['infection_percentage']

print(f"Detected {len(regions)} regions")
print(f"Infection: {infection_pct:.2f}%")
```

---

## Troubleshooting

### Issue: "Module not found"
```bash
pip install -r requirements.txt
```

### Issue: No regions detected
- Increase CLAHE clip limit (2.0 → 3.0)
- Lower Canny thresholds (50/150 → 30/100)
- Increase denoise strength

### Issue: Too many false positives
- Increase Canny thresholds (50/150 → 80/200)
- Decrease CLAHE clip limit (2.0 → 1.5)
- Increase minimum region area

---

## Example Outputs Explained

### Complete Pipeline (01_complete_pipeline.png)
Shows transformation at each stage:
- Original → Denoised → Enhanced → Edges → Binary → Segmented → Detected

### Denoising Comparison (02_denoising_comparison.png)
Compares three approaches:
- Original (noisy)
- Gaussian Blur (smooth)
- Median Filter (edge-preserving) ← Best for ultrasound

### Enhancement Comparison (03_enhancement_comparison.png)
Different contrast methods:
- Histogram Equalization (global)
- CLAHE Standard (local, moderate)
- CLAHE Strong (local, aggressive)

### Final Report (06_final_report.png)
Professional summary showing:
- Detected regions with overlays
- Region count and statistics
- Infection percentage
- Top regions details

---

## Processing Steps Explained

### Step-by-Step What Happens:

1. **Load** → Read ultrasound image
2. **Resize** → Standardize to 512×512
3. **Grayscale** → Convert to single channel
4. **Denoise** → Remove speckle noise (Median filter)
5. **Enhance** → Improve contrast (CLAHE)
6. **Detect Edges** → Find boundaries (Canny)
7. **Segment** → Create binary regions (Otsu)
8. **Refine** → Clean up (Morphological ops)
9. **Detect** → Find suspicious regions (Contours)
10. **Analyze** → Extract metrics (Area, circularity, etc.)
11. **Visualize** → Create output images
12. **Report** → Generate statistics

---

## Performance

| Task | Time |
|------|------|
| Full pipeline | ~500 ms |
| Visualizations | ~300 ms |
| Total (with output) | ~800 ms |

**System:** CPU-based, no GPU needed

---

## Next Steps

1. **Read README.md** - Complete documentation
2. **Read INSTALLATION.md** - Detailed setup guide
3. **Check report/Project_Report.md** - Academic report
4. **Experiment** - Try with your own images
5. **Customize** - Modify code as needed

---

## File Structure

```
Bladder_Enhancement_System/
├── src/
│   ├── main.py          <- Run this
│   ├── gui.py           <- Or this for GUI
│   ├── preprocessing.py
│   ├── enhancement.py
│   ├── segmentation.py
│   ├── detection.py
│   └── visualization.py
├── dataset/
│   └── bladder_images/  <- Put your images here
├── outputs/             <- Results appear here
├── README.md
├── INSTALLATION.md
├── requirements.txt
└── report/
    └── Project_Report.md
```

---

## Tips & Tricks

### Best Results With:
- Clear artifact boundaries
- Adequate image contrast
- Minimal noise artifacts

### Parameter Tuning:
- **High-quality images**: Use default settings
- **Noisy images**: Increase denoise strength
- **Low contrast**: Increase CLAHE clip limit
- **Too many false positives**: Increase edge thresholds

### Batch Processing:
```python
import os
from src.main import BladderImageProcessor

for img_file in os.listdir('dataset/bladder_images'):
    proc = BladderImageProcessor(
        image_path=f'dataset/bladder_images/{img_file}'
    )
    proc.process_image()
```

---

## Support

- **Installation Issues** → See INSTALLATION.md
- **Usage Questions** → See README.md
- **Algorithm Details** → See report/Project_Report.md
- **Code Comments** → Read the source code (well-commented!)

---

**Ready to go?** Start with: `python src/main.py`

**Questions?** Check the documentation files included in the project.

---

Last Updated: 2024  
Version: 1.0
