"""
GUI MODULE - TKINTER INTERFACE
================================
User-friendly graphical interface for bladder image processing.

Features:
    - Image selection and loading
    - Real-time parameter adjustment with sliders
    - Live preview of processing stages
    - Batch processing support
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter import scrolledtext
import cv2
import numpy as np
from PIL import Image, ImageTk
import threading
import os
from pathlib import Path

# Import processing modules
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from preprocessing import load_image, resize_image, convert_to_grayscale, remove_noise
from enhancement import clahe_enhancement, histogram_equalization
from segmentation import otsu_thresholding, morphological_opening, morphological_closing
from detection import canny_edge_detection, detect_contours, analyze_suspicious_regions, draw_detections
from visualization import save_figure, compare_images_2x2


class BladderProcessorGUI:
    """
    Tkinter GUI for bladder image processing system.
    """

    def __init__(self, root):
        """
        Initialize GUI.

        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("Bladder Stone/Infection Detection System")
        self.root.geometry("1400x900")

        # Variables
        self.image_path = tk.StringVar()
        self.current_image = None
        self.original_image = None
        self.processed_image = None

        # Processing parameters
        self.denoise_strength = tk.IntVar(value=5)
        self.clahe_clip_limit = tk.DoubleVar(value=2.0)
        self.clahe_tile_size = tk.IntVar(value=8)
        self.canny_threshold1 = tk.IntVar(value=50)
        self.canny_threshold2 = tk.IntVar(value=150)
        self.morph_kernel = tk.IntVar(value=5)

        # Create GUI layout
        self.setup_gui()

    def setup_gui(self):
        """
        Set up GUI layout and widgets.
        """
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left panel - Controls
        left_panel = ttk.Frame(main_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))

        # Image selection
        ttk.Label(left_panel, text="Image Selection", font=("Arial", 12, "bold")).pack()
        ttk.Button(left_panel, text="Open Image",
                  command=self.load_image_dialog).pack(fill=tk.X, pady=5)
        ttk.Button(left_panel, text="Use Sample Image",
                  command=self.load_sample_image).pack(fill=tk.X, pady=5)
        ttk.Label(left_panel, textvariable=self.image_path, wraplength=200).pack(pady=5)

        # Separator
        ttk.Separator(left_panel, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # Processing parameters
        ttk.Label(left_panel, text="Processing Parameters", font=("Arial", 12, "bold")).pack()

        # Denoise strength
        ttk.Label(left_panel, text=f"Denoise Strength: {self.denoise_strength.get()}").pack()
        denoise_scale = ttk.Scale(left_panel, from_=1, to=15, orient=tk.HORIZONTAL,
                                 variable=self.denoise_strength, command=lambda v: self.update_preview())
        denoise_scale.pack(fill=tk.X, pady=5)

        # CLAHE parameters
        ttk.Label(left_panel, text=f"CLAHE Clip Limit: {self.clahe_clip_limit.get():.1f}").pack()
        clahe_clip_scale = ttk.Scale(left_panel, from_=1.0, to=5.0, orient=tk.HORIZONTAL,
                                     variable=self.clahe_clip_limit, command=lambda v: self.update_preview())
        clahe_clip_scale.pack(fill=tk.X, pady=5)

        ttk.Label(left_panel, text=f"CLAHE Tile Size: {self.clahe_tile_size.get()}").pack()
        clahe_tile_scale = ttk.Scale(left_panel, from_=4, to=16, orient=tk.HORIZONTAL,
                                     variable=self.clahe_tile_size, command=lambda v: self.update_preview())
        clahe_tile_scale.pack(fill=tk.X, pady=5)

        # Canny edge detection parameters
        ttk.Label(left_panel, text=f"Canny Threshold 1: {self.canny_threshold1.get()}").pack()
        canny1_scale = ttk.Scale(left_panel, from_=10, to=100, orient=tk.HORIZONTAL,
                                variable=self.canny_threshold1, command=lambda v: self.update_preview())
        canny1_scale.pack(fill=tk.X, pady=5)

        ttk.Label(left_panel, text=f"Canny Threshold 2: {self.canny_threshold2.get()}").pack()
        canny2_scale = ttk.Scale(left_panel, from_=50, to=250, orient=tk.HORIZONTAL,
                                variable=self.canny_threshold2, command=lambda v: self.update_preview())
        canny2_scale.pack(fill=tk.X, pady=5)

        # Separator
        ttk.Separator(left_panel, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # Action buttons
        ttk.Label(left_panel, text="Actions", font=("Arial", 12, "bold")).pack()
        ttk.Button(left_panel, text="Update Preview",
                  command=self.update_preview).pack(fill=tk.X, pady=5)
        ttk.Button(left_panel, text="Process & Save Results",
                  command=self.process_and_save).pack(fill=tk.X, pady=5)
        ttk.Button(left_panel, text="Export Report",
                  command=self.export_report).pack(fill=tk.X, pady=5)
        ttk.Button(left_panel, text="Clear",
                  command=self.clear_all).pack(fill=tk.X, pady=5)

        # Right panel - Display
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Notebook for tabs
        notebook = ttk.Notebook(right_panel)
        notebook.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Original image
        self.original_label = ttk.Label(notebook)
        notebook.add(self.original_label, text="Original")

        # Tab 2: Processed image
        self.processed_label = ttk.Label(notebook)
        notebook.add(self.processed_label, text="Processed")

        # Tab 3: Pipeline comparison
        self.pipeline_label = ttk.Label(notebook)
        notebook.add(self.pipeline_label, text="Pipeline")

        # Tab 4: Information
        info_frame = ttk.Frame(notebook)
        notebook.add(info_frame, text="Info")

        self.info_text = scrolledtext.ScrolledText(info_frame, height=30, width=60)
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def load_image_dialog(self):
        """
        Open file dialog to select image.
        """
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png"), ("All Files", "*.*")]
        )

        if file_path:
            self.image_path.set(file_path)
            self.load_image(file_path)

    def load_sample_image(self):
        """
        Load synthetic ultrasound sample image.
        """
        height, width = 512, 512
        image = np.zeros((height, width), dtype=np.uint8)

        # Add tissue-like background
        noise = np.random.normal(80, 20, (height, width))
        image = np.clip(noise, 0, 255).astype(np.uint8)

        # Add simulated stone
        cv2.circle(image, (width//3, height//2), 40, 200, -1)

        # Add infected region
        cv2.ellipse(image, (2*width//3, height//2), (50, 35), 45, 0, 360, 150, -1)

        # Add artifacts
        cv2.circle(image, (width//2, height//3), 30, 120, -1)

        self.original_image = image
        self.image_path.set("(Sample Ultrasound Image)")
        self.display_image(image, self.original_label)
        self.update_info("Sample ultrasound image loaded successfully!")

    def load_image(self, file_path):
        """
        Load image from file.

        Args:
            file_path (str): Path to image file
        """
        image = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)

        if image is None:
            messagebox.showerror("Error", f"Could not load image: {file_path}")
            return

        # Resize to standard size
        image = cv2.resize(image, (512, 512))
        self.original_image = image
        self.display_image(image, self.original_label)
        self.update_info(f"Image loaded: {file_path}\nSize: {image.shape}")

    def display_image(self, image, label_widget):
        """
        Display image in GUI.

        Args:
            image (ndarray): Image to display
            label_widget: Tkinter label to display in
        """
        if image is None:
            return

        # Convert to RGB if grayscale
        if len(image.shape) == 2:
            display_image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        else:
            display_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Resize for display
        display_size = (450, 450)
        display_image = cv2.resize(display_image, display_size)

        # Convert to PIL
        pil_image = Image.fromarray(display_image)
        photo = ImageTk.PhotoImage(pil_image)

        label_widget.config(image=photo)
        label_widget.image = photo

    def update_preview(self):
        """
        Update preview with current parameters.
        """
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return

        try:
            image = self.original_image.copy()

            # Denoising
            kernel_size = self.denoise_strength.get()
            if kernel_size % 2 == 0:
                kernel_size += 1
            image = cv2.medianBlur(image, kernel_size)

            # Enhancement
            clahe = cv2.createCLAHE(clipLimit=self.clahe_clip_limit.get(),
                                   tileGridSize=(self.clahe_tile_size.get(), self.clahe_tile_size.get()))
            image = clahe.apply(image)

            # Edge detection
            edges = cv2.Canny(image, self.canny_threshold1.get(), self.canny_threshold2.get())

            # Segmentation
            _, binary = cv2.threshold(edges, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            # Morphological operations
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (self.morph_kernel.get(), self.morph_kernel.get()))
            binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

            self.processed_image = binary
            self.display_image(binary, self.processed_label)
            self.update_info(f"Preview updated with current parameters")

        except Exception as e:
            messagebox.showerror("Error", f"Error in preview: {e}")

    def process_and_save(self):
        """
        Process image and save results (threaded).
        """
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please load an image first")
            return

        # Run in separate thread to not freeze GUI
        thread = threading.Thread(target=self._process_and_save_thread)
        thread.start()

    def _process_and_save_thread(self):
        """
        Threaded processing function.
        """
        try:
            self.update_info("Processing image... Please wait...")

            image = self.original_image.copy()

            # Denoising
            image = cv2.medianBlur(image, self.denoise_strength.get())

            # Enhancement
            clahe = cv2.createCLAHE(clipLimit=self.clahe_clip_limit.get(),
                                   tileGridSize=(self.clahe_tile_size.get(), self.clahe_tile_size.get()))
            image = clahe.apply(image)

            # Edge detection
            edges = cv2.Canny(image, self.canny_threshold1.get(), self.canny_threshold2.get())

            # Segmentation
            _, binary = cv2.threshold(edges, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            # Morphological operations
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (self.morph_kernel.get(), self.morph_kernel.get()))
            binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

            # Save results
            os.makedirs('outputs', exist_ok=True)
            cv2.imwrite('outputs/processed_result.png', binary)
            cv2.imwrite('outputs/enhanced.png', image)

            # Detect contours
            contours, _ = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            detected = cv2.cvtColor(self.original_image, cv2.COLOR_GRAY2BGR)
            cv2.drawContours(detected, contours, -1, (0, 255, 0), 2)
            cv2.imwrite('outputs/detected_regions.png', detected)

            self.update_info(f"Processing complete!\nResults saved to 'outputs' folder\n"
                            f"Contours detected: {len(contours)}")
            messagebox.showinfo("Success", f"Results saved to outputs folder!\n"
                               f"Detected {len(contours)} regions")

        except Exception as e:
            messagebox.showerror("Error", f"Error during processing: {e}")

    def export_report(self):
        """
        Export processing report.
        """
        if self.original_image is None:
            messagebox.showwarning("Warning", "Please process an image first")
            return

        try:
            os.makedirs('outputs', exist_ok=True)

            report_path = 'outputs/gui_report.txt'
            with open(report_path, 'w') as f:
                f.write("="*70 + "\n")
                f.write("BLADDER DETECTION ANALYSIS - GUI REPORT\n")
                f.write("="*70 + "\n\n")
                f.write("PROCESSING PARAMETERS:\n")
                f.write(f"  Denoise Strength: {self.denoise_strength.get()}\n")
                f.write(f"  CLAHE Clip Limit: {self.clahe_clip_limit.get()}\n")
                f.write(f"  CLAHE Tile Size: {self.clahe_tile_size.get()}\n")
                f.write(f"  Canny Threshold 1: {self.canny_threshold1.get()}\n")
                f.write(f"  Canny Threshold 2: {self.canny_threshold2.get()}\n")
                f.write(f"  Morphological Kernel: {self.morph_kernel.get()}\n")

            messagebox.showinfo("Success", f"Report saved to {report_path}")

        except Exception as e:
            messagebox.showerror("Error", f"Error saving report: {e}")

    def update_info(self, message):
        """
        Update information text box.

        Args:
            message (str): Message to display
        """
        self.info_text.insert(tk.END, message + "\n")
        self.info_text.see(tk.END)
        self.root.update()

    def clear_all(self):
        """
        Clear all data and reset GUI.
        """
        self.original_image = None
        self.processed_image = None
        self.image_path.set("")
        self.info_text.delete('1.0', tk.END)
        self.original_label.config(image='')
        self.processed_label.config(image='')
        self.update_info("Cleared all data")


def run_gui():
    """
    Launch the GUI application.
    """
    root = tk.Tk()
    app = BladderProcessorGUI(root)
    root.mainloop()


if __name__ == '__main__':
    run_gui()
