# Web Application Setup & Usage Guide

## Bladder Stone/Infection Detection System - Web Interface

**Modern medical image processing application with interactive web interface**

---

## What's New

### Desktop Version → Web Version
The project has been converted from a desktop/folder-based application to a modern web application while **keeping ALL image processing algorithms unchanged**.

**Previous System**: 
- Desktop tool
- Process images from folders
- Save outputs to output folder

**New System**:
- Web-based interface
- Upload images via browser
- View all results on same page
- Real-time processing

---

## Quick Start (3 Steps)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Flask Application
```bash
python app.py
```

### 3. Open Browser
```
http://localhost:5000
```

**That's it!** The web application is now ready.

---

## Features

### User Interface
- ✅ Modern, responsive design
- ✅ Drag-and-drop image upload
- ✅ Real-time processing
- ✅ Beautiful result visualization
- ✅ Interactive analysis metrics

### Image Processing
- ✅ All original IPP algorithms intact
- ✅ Noise removal (Median filter)
- ✅ Contrast enhancement (CLAHE)
- ✅ Edge detection (Canny)
- ✅ Segmentation (Otsu + Morphology)
- ✅ Region analysis
- ✅ Heatmap generation

### Results Display
- ✅ 9 processing stages shown
- ✅ Detailed analysis metrics
- ✅ Top detected regions table
- ✅ Infection percentage calculation
- ✅ Side-by-side comparisons

---

## How to Use

### Method 1: Upload Your Image

1. **Open Application**
   - Go to http://localhost:5000

2. **Upload Image**
   - Click "Browse Files" or drag-and-drop
   - Supported formats: JPG, PNG, JPEG, BMP, TIFF

3. **Process**
   - Click "Process Image" button
   - Wait for processing to complete (~1 second)

4. **View Results**
   - All 9 processing stages displayed
   - Analysis metrics shown
   - Top detected regions listed

### Method 2: Try Sample

1. Click "Try Sample" button
2. Automatic processing of synthetic ultrasound image
3. See instant results with sample data

### Method 3: Clear & Restart

1. Click "Clear" button
2. Ready to process another image

---

## Project Structure

```
project/
│
├── app.py                          ← Flask application (RUN THIS)
├── requirements.txt                ← Dependencies
│
├── templates/
│   └── index.html                  ← Web interface
│
├── static/
│   ├── css/
│   │   └── style.css               ← Styling
│   ├── uploads/                    ← Temporary uploads
│   └── results/                    ← Temporary results
│
├── src/                            ← Image processing modules (UNCHANGED)
│   ├── preprocessing.py
│   ├── enhancement.py
│   ├── segmentation.py
│   ├── detection.py
│   └── visualization.py
│
└── [Other docs and files]
```

---

## API Endpoints

### 1. **GET** `/`
**Purpose**: Load main application interface

**Response**: HTML page with upload interface

---

### 2. **POST** `/api/upload`
**Purpose**: Upload and process image

**Request**:
```
Content-Type: multipart/form-data
Body: file (image file)
```

**Response**:
```json
{
  "success": true,
  "results": {
    "original": "data:image/png;base64,...",
    "grayscale": "data:image/png;base64,...",
    "denoised": "data:image/png;base64,...",
    "enhanced": "data:image/png;base64,...",
    "edges": "data:image/png;base64,...",
    "binary": "data:image/png;base64,...",
    "segmented": "data:image/png;base64,...",
    "detected": "data:image/png;base64,...",
    "heatmap": "data:image/png;base64,..."
  },
  "analysis": {
    "num_regions": 3,
    "infection_percentage": 5.18,
    "timestamp": "2024-05-18 20:00:00",
    "regions": [
      {
        "index": 1,
        "area": 5542.0,
        "perimeter": 284.49,
        "circularity": 0.8605
      }
    ]
  }
}
```

---

### 3. **GET** `/api/sample`
**Purpose**: Generate and process sample image

**Response**: Same as `/api/upload` but with sample data

---

### 4. **GET** `/health`
**Purpose**: Health check endpoint

**Response**:
```json
{
  "status": "healthy",
  "app": "Bladder Detection System"
}
```

---

## Processing Pipeline (Same as Before)

```
User Uploads Image
        ↓
[PREPROCESSING]
 • Resize to 512×512
 • Convert to grayscale
        ↓
[DENOISING]
 • Median filter
        ↓
[ENHANCEMENT]
 • CLAHE (Contrast Limited Adaptive Histogram Equalization)
        ↓
[EDGE DETECTION]
 • Canny algorithm
        ↓
[SEGMENTATION]
 • Binary thresholding (Otsu)
 • Morphological operations
        ↓
[DETECTION]
 • Contour detection
 • Region analysis
        ↓
[ANALYSIS]
 • Calculate infection percentage
 • Extract region properties
        ↓
Display on Webpage
```

---

## File Uploads

### Supported Formats
- JPG/JPEG
- PNG
- BMP
- TIFF

### Size Limits
- Maximum: 50 MB per image
- Recommended: 1-10 MB

### Storage
- Uploads temporarily stored in `static/uploads/`
- Cleaned up automatically

---

## Results Displayed

1. **Original Image** - Input ultrasound
2. **Grayscale** - Color space conversion
3. **Denoised** - Noise removal result
4. **Enhanced** - Contrast enhancement
5. **Edges** - Edge detection
6. **Binary** - Threshold result
7. **Segmented** - After morphological ops
8. **Detected** - Final regions highlighted
9. **Heatmap** - Intensity visualization

---

## Analysis Metrics

### Displayed Metrics
- **Regions Detected**: Number of suspicious regions found
- **Infection %**: Percentage of image showing abnormalities
- **Status**: Processing status (OK, Processing, Error)
- **Timestamp**: When processing occurred

### Region Details
For each detected region:
- **Area**: Size in pixels
- **Perimeter**: Boundary length
- **Circularity**: Shape measure (1.0 = perfect circle)

---

## Troubleshooting

### "Cannot connect to localhost:5000"
```bash
# Make sure app is running
python app.py

# If port 5000 is in use, modify app.py:
# Change: app.run(port=5000)
# To:     app.run(port=5001)
```

### "File upload failed"
- Check file size (max 50 MB)
- Verify file format (JPG, PNG, BMP, TIFF)
- Ensure directory permissions

### "Processing takes too long"
- Normal processing time: ~1 second
- First run may be slower
- Check system resources

### "Results not displaying"
- Refresh the browser page
- Check browser console for errors (F12)
- Try sample image first

---

## Configuration

### Change Port
Edit `app.py`:
```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)  # Change 5000
```

### Change Upload Folder
Edit `app.py`:
```python
app.config['UPLOAD_FOLDER'] = 'custom/path'
```

### Disable Debug Mode (Production)
Edit `app.py`:
```python
app.run(debug=False, host='0.0.0.0', port=5000)
```

---

## Performance

| Operation | Time |
|-----------|------|
| Image Upload | ~100 ms |
| Processing | ~500 ms |
| Results Display | ~200 ms |
| **Total** | **~800 ms** |

---

## Browser Compatibility

✅ Chrome/Chromium  
✅ Firefox  
✅ Safari  
✅ Edge  

**Recommended**: Latest version of Chrome or Firefox

---

## Security Notes

- File uploads are size-limited (50 MB)
- Temporary files are cleaned up
- No personal data is stored
- HTTPS recommended for production

---

## Technical Details

### Backend
- **Framework**: Flask (Python)
- **Image Processing**: OpenCV
- **Image Format**: Base64 encoded PNG

### Frontend
- **Framework**: Bootstrap 5
- **Icons**: Font Awesome
- **Styling**: Custom CSS with Glass Morphism

### Communication
- **Protocol**: HTTP REST API
- **Format**: JSON
- **Encoding**: Base64 for images

---

## Deployment

### Local Development
```bash
python app.py
```

### Production (Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker (Optional)
Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

Run:
```bash
docker build -t bladder-detection .
docker run -p 5000:5000 bladder-detection
```

---

## Important Notes

✅ **All original IPP algorithms preserved**  
✅ **No deep learning models required**  
✅ **Works on any CPU-based system**  
✅ **Modern, responsive UI**  
✅ **Educational quality code**  

---

## Next Steps

1. ✅ Install: `pip install -r requirements.txt`
2. ✅ Run: `python app.py`
3. ✅ Open: http://localhost:5000
4. ✅ Upload: Select your image
5. ✅ Process: Click Process button
6. ✅ View: See all results on webpage

---

## FAQ

**Q: Do I need to install deep learning frameworks?**
A: No! All processing uses classical image processing only.

**Q: Can I use this for clinical diagnosis?**
A: No. This is an educational tool only. Always consult medical professionals.

**Q: What image formats are supported?**
A: JPG, PNG, JPEG, BMP, TIFF

**Q: How long does processing take?**
A: Approximately 800 milliseconds per image.

**Q: Can I run this on a server?**
A: Yes! See deployment section above.

**Q: Are results saved anywhere?**
A: Temporary files are cleaned up. No permanent storage unless you implement it.

---

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review Flask error logs
3. Check browser console (F12)
4. Verify all dependencies installed

---

**Version**: 1.0 (Web Version)  
**Date**: May 18, 2024  
**Status**: Production Ready

Happy image processing! 🚀

