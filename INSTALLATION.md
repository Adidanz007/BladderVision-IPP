# Installation & Setup Guide

## Complete Step-by-Step Installation

### System Requirements
- **Operating System**: Windows 10/11, Ubuntu 20.04+, macOS 10.14+
- **Python Version**: 3.7 or higher
- **RAM**: Minimum 2GB (4GB recommended)
- **Disk Space**: 500MB for project + dependencies

---

## Installation Steps

### Step 1: Verify Python Installation

**Windows:**
```bash
python --version
pip --version
```

**Linux/Mac:**
```bash
python3 --version
pip3 --version
```

Expected output: `Python 3.7.x` or higher

If Python not found, download from [python.org](https://www.python.org/downloads/)

---

### Step 2: Navigate to Project Directory

**Windows (Command Prompt):**
```bash
cd "C:\path\to\Bladder_Enhancement_System"
```

**Linux/Mac (Terminal):**
```bash
cd /path/to/Bladder_Enhancement_System
```

---

### Step 3: Create Virtual Environment (Recommended)

#### Option A: Using venv (Built-in)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

Expected: Prompt prefix changes to `(venv)`

#### Option B: Using conda

```bash
conda create -n bladder python=3.9
conda activate bladder
```

---

### Step 4: Install Dependencies

```bash
# Make sure you're in project directory with requirements.txt
pip install -r requirements.txt
```

**Installation output:**
```
Collecting opencv-python==4.8.1.78
Collecting numpy==1.24.3
Collecting matplotlib==3.8.2
Collecting Pillow==10.0.0
...
Successfully installed opencv-python-4.8.1.78 numpy-1.24.3 ...
```

**Verify installation:**
```bash
python -c "import cv2; import numpy; import matplotlib; print('✓ All packages installed successfully')"
```

---

### Step 5: Prepare Dataset Directory

```bash
# Create dataset folder structure
mkdir dataset
mkdir dataset/bladder_images
```

**Place your ultrasound images in:**
```
dataset/bladder_images/
├── image1.jpg
├── image2.png
├── scan1.jpeg
└── ...
```

Supported formats: JPG, JPEG, PNG, BMP, TIFF

---

### Step 6: Create Output Directories

```bash
# Create output folder
mkdir outputs
mkdir report
mkdir logs
```

---

## Verification

### Test Basic Functionality

```bash
# Test Python environment
python -c "
import cv2
import numpy as np
import matplotlib.pyplot as plt
print('OpenCV version:', cv2.__version__)
print('NumPy version:', np.__version__)
print('Matplotlib version:', plt.matplotlib.__version__)
"
```

Expected output:
```
OpenCV version: 4.8.1
NumPy version: 1.24.3
Matplotlib version: 3.8.2
```

### Test Import of Project Modules

```python
python -c "
import sys
sys.path.insert(0, 'src')
from preprocessing import load_image
from enhancement import clahe_enhancement
from segmentation import otsu_thresholding
from detection import canny_edge_detection
from visualization import display_single_image
print('✓ All project modules imported successfully')
"
```

---

## Running the Application

### Method 1: Command Line (Automatic)

```bash
# With built-in sample image
python src/main.py

# With specific image
python src/main.py --image dataset/bladder_images/sample.jpg
```

Expected output:
```
======================================================================
BLADDER STONE/INFECTION DETECTION SYSTEM INITIALIZED
======================================================================

[STEP 1] Loading Input Image...
----------------------------------------------------------------------
Creating synthetic ultrasound sample image...
✓ Image loaded successfully: ...

[STEP 2] Preprocessing...
...

Processing complete!
Results saved to: C:\path\to\outputs
```

### Method 2: Graphical Interface

```bash
python src/gui.py
```

**GUI Features:**
- Load custom images via file dialog
- Real-time parameter adjustment
- Live preview
- Export results

### Method 3: Python Script

```python
from src.main import BladderImageProcessor

processor = BladderImageProcessor(
    image_path='dataset/bladder_images/sample.jpg',
    output_dir='outputs'
)
processor.process_image()
```

---

## Troubleshooting Installation

### Issue: "Python not found"

**Solution:**
1. Download Python from [python.org](https://www.python.org/)
2. During installation, **check "Add Python to PATH"**
3. Restart terminal/command prompt
4. Verify: `python --version`

### Issue: "pip command not found"

**Windows:**
```bash
python -m pip --version
python -m pip install -r requirements.txt
```

**Linux/Mac:**
```bash
python3 -m pip --version
python3 -m pip install -r requirements.txt
```

### Issue: Permission denied during installation

**Windows PowerShell:**
```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Linux/Mac:**
```bash
# Use sudo (may be needed for system Python)
sudo pip3 install -r requirements.txt

# Or better, use virtual environment (no sudo needed)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: "ModuleNotFoundError: No module named 'cv2'"

**Solution:**
```bash
# Ensure you're in project directory
# Reinstall OpenCV
pip install --upgrade opencv-python

# Or specifically
pip install opencv-python==4.8.1.78
```

### Issue: "ImportError: cannot import name 'CLAHE' from opencv"

**Solution:**
```bash
# Update OpenCV
pip install --upgrade opencv-python

# Check OpenCV version
python -c "import cv2; print(cv2.__version__)"
```

Minimum required: `opencv-python>=4.5.0`

### Issue: Tkinter not found (GUI won't launch)

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install python3-tk python3-dev
```

**Fedora/RHEL:**
```bash
sudo dnf install python3-tkinter
```

**macOS:**
```bash
# Tkinter included with Python from python.org
# Or via homebrew:
brew install python-tk@3.9
```

**Windows:**
Tkinter is included with Python. If missing:
1. Uninstall Python
2. Reinstall and check "tcl/tk and IDLE" option

### Issue: Matplotlib display issues

**Linux (if display issues):**
```bash
# Use non-interactive backend
python -c "
import matplotlib
matplotlib.use('Agg')
"
```

**Or in code:**
```python
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
```

---

## Platform-Specific Notes

### Windows 10/11

**Best Practice:**
1. Use Command Prompt or PowerShell
2. Use virtual environment
3. Ensure Python is in PATH

**Quick Setup:**
```batch
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

### Ubuntu/Debian

**Dependencies:**
```bash
sudo apt-get install python3 python3-pip python3-dev
sudo apt-get install python3-tk  # For GUI
```

**Setup:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 src/main.py
```

### macOS

**Prerequisites:**
```bash
# Install Homebrew if not present
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python@3.9
```

**Setup:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 src/main.py
```

---

## Updating Dependencies

### Update All Packages

```bash
pip install --upgrade -r requirements.txt
```

### Update Specific Package

```bash
pip install --upgrade opencv-python
```

### Check for Outdated Packages

```bash
pip list --outdated
```

---

## Project Structure After Installation

```
Bladder_Enhancement_System/
├── venv/                          # Virtual environment (optional)
├── dataset/
│   └── bladder_images/           # Your ultrasound images
├── outputs/                       # Generated results
├── report/                        # Project reports
├── logs/                          # Processing logs
├── src/
│   ├── preprocessing.py
│   ├── enhancement.py
│   ├── segmentation.py
│   ├── detection.py
│   ├── visualization.py
│   ├── main.py
│   └── gui.py
├── requirements.txt
├── README.md
├── INSTALLATION.md                # This file
└── .gitignore (optional)
```

---

## First Run Checklist

✅ Python 3.7+ installed  
✅ Dependencies installed (`pip install -r requirements.txt`)  
✅ `dataset/bladder_images/` folder created  
✅ `outputs/` folder created  
✅ Verified imports work  
✅ Run test: `python src/main.py`  

---

## Common Commands Reference

### Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### Deactivate Virtual Environment

```bash
deactivate
```

### Run Main Program

```bash
python src/main.py
```

### Launch GUI

```bash
python src/gui.py
```

### View Help

```bash
python src/main.py --help
```

### Process Specific Image

```bash
python src/main.py --image path/to/image.jpg
```

---

## Testing After Installation

### Quick Test Script

Create `test_installation.py`:

```python
#!/usr/bin/env python
"""Quick installation test"""

import sys
sys.path.insert(0, 'src')

print("Testing imports...")

try:
    import cv2
    print(f"✓ OpenCV {cv2.__version__}")
except ImportError:
    print("✗ OpenCV not found")
    sys.exit(1)

try:
    import numpy
    print(f"✓ NumPy {numpy.__version__}")
except ImportError:
    print("✗ NumPy not found")
    sys.exit(1)

try:
    import matplotlib
    print(f"✓ Matplotlib {matplotlib.__version__}")
except ImportError:
    print("✗ Matplotlib not found")
    sys.exit(1)

try:
    from PIL import Image
    print("✓ Pillow installed")
except ImportError:
    print("✗ Pillow not found")
    sys.exit(1)

try:
    from preprocessing import load_sample_ultrasound_image
    print("✓ Project modules imported")
except ImportError as e:
    print(f"✗ Project module error: {e}")
    sys.exit(1)

# Test creating sample image
print("\nTesting sample image generation...")
try:
    img = load_sample_ultrasound_image()
    print(f"✓ Sample image created: {img.shape}")
except Exception as e:
    print(f"✗ Sample image error: {e}")
    sys.exit(1)

print("\n✓ All tests passed! Installation successful!")
```

Run it:
```bash
python test_installation.py
```

---

## Getting Help

If you encounter issues:

1. **Check this guide** for common problems
2. **Read error messages carefully** - they often indicate the solution
3. **Verify file paths** - use absolute paths if relative paths don't work
4. **Check Python version** - must be 3.7+
5. **Reinstall if stuck**: 
   ```bash
   pip uninstall -r requirements.txt
   pip install -r requirements.txt
   ```

---

## Next Steps

After successful installation:

1. **Read README.md** for feature overview
2. **Run `python src/main.py`** to process sample image
3. **Check `outputs/` folder** for generated results
4. **Try GUI**: `python src/gui.py`
5. **Experiment with parameters** using slider controls
6. **Add your own images** to `dataset/bladder_images/`

---

**Installation complete!** 🎉

You're ready to process bladder ultrasound images with the detection system.
