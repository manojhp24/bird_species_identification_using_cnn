# Bird Species Identification System

A Flask-based web application that utilizes deep learning Convolutional Neural Networks (CNNs) to classify bird photographs. The system allows users to upload bird images and select a target neural architecture (VGG16, ResNet50, or EfficientNetB3) to return primary predictions, confidence metrics, and a sorted Top 5 distribution list in a clean ERP/Admin Dashboard-style user interface.

---

## Key Features
* **Multi-Model Inference**: Support for VGG16, ResNet50, and EfficientNetB3 architectures.
* **Decoupled Architecture**: Strictly separated layers for model loading, pre-processing, prediction execution, and route coordination.
* **Real-time Validations**: Rejects unsupported formats (only PNG, JPG, JPEG, WEBP allowed) and limits file sizes up to 10MB on both client and server.
* **Dynamic Label Decoder**: Dynamically maps network outputs using `models/class_names.json` (supports list structures and exported `class_indices` training maps).
* **Minimalist UI/UX**: Clean dashboard layout featuring drag-and-drop file areas, visual file previews, and detailed results tables.

---

## Installation & Setup Guide

Follow these steps to deploy and run this application on a new machine or device.

### Prerequisites
Make sure the target device has the following installed:
* **Python 3.9, 3.10, or 3.11** (TensorFlow compatibility is optimized for these versions)
* **pip** (Python package installer)

---

### Step 1: Clone or Copy the Code base
Copy the project folder to the target device, or clone the repository to your local workspace:
```bash
git clone <repository-url>
cd Bird_classifiction_using_CNN
```

### Step 2: Set Up a Virtual Environment
It is highly recommended to isolate dependencies inside a virtual environment.

* **On Windows (PowerShell or CMD):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\activate
  ```
* **On macOS / Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### Step 3: Install Dependencies
Install the required packages listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### Step 4: Transfer the Trained Model Weights
Because deep learning weights are large, they are excluded from Git version control. You must manually copy the trained `.keras` files into the `models/` directory on the new device:

Make sure the following files are present under the `models/` directory:
1. `models/bird_species_vgg16.keras`
2. `models/bird_classifier_resnet50.keras`
3. `models/efficientnetb3_best.keras`
4. `models/class_names.json` *(The index-to-name mapping matching your training setup)*

### Step 5: Boot the Flask Application
Run the entry point script `app.py`:
```bash
python app.py
```

Upon boot, the application console logs will print initialization outputs as it loads the models into memory:
```text
Loading VGG16 model...
✓ VGG16 loaded

Loading RESNET50 model...
✓ RESNET50 loaded

Loading EFFICIENTNETB3 model...
✓ EFFICIENTNETB3 loaded

All models loaded successfully.
 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

Open your browser and navigate to **[http://127.0.0.1:5000](http://127.0.0.1:5000)** to use the system.

---

## Project Structure

```text
├── app.py                      # Application entry point & factory
├── config.py                   # Global application configurations
├── requirements.txt            # Python dependencies lists
├── .gitignore                  # Git untracked patterns
├── models/
│   ├── class_names.json        # Index mapping of the 200 bird species
│   ├── bird_species_vgg16.keras      # Trained VGG16 model weights
│   ├── bird_classifier_resnet50.keras # Trained ResNet50 model weights
│   └── efficientnetb3_best.keras      # Trained EfficientNetB3 weights
├── routes/
│   └── main.py                 # HTTP route handlers (GET /, POST /predict)
├── services/
│   ├── image_preprocessing.py  # Image resizing and normalization
│   ├── model_loader.py         # Memory caching for Keras models
│   ├── predictor.py            # inference executor and post-processing
│   └── upload_service.py       # File saver and size validators
├── static/
│   ├── js/
│   │   └── script.js           # Client-side validation & preview logic
│   └── uploads/                # Directory storing uploaded photos (gitignored)
└── templates/
    ├── base.html               # Shared HTML layout structure
    ├── index.html              # Upload page UI
    └── result.html             # Classification results report UI
```
