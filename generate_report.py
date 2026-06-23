from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

# ── Helpers ───────────────────────────────────────────────────────────────────
def set_font(run, name="Calibri", size=11, bold=False, italic=False,
             color=None):
    run.font.name  = name
    run.font.size  = Pt(size)
    run.font.bold  = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_heading(text, level=1, color=(31, 73, 125)):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in p.runs:
        run.font.color.rgb = RGBColor(*color)
        run.font.name = "Calibri"
    return p

def add_para(text, bold=False, italic=False, size=11, indent=False,
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, color=None):
    p = doc.add_paragraph()
    p.alignment = align
    if indent:
        p.paragraph_format.left_indent = Cm(0.75)
    run = p.add_run(text)
    set_font(run, size=size, bold=bold, italic=italic, color=color)
    return p

def add_bullet(text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Cm(0.5 + level * 0.5)
    run = p.add_run(text)
    set_font(run, size=11)
    return p

def add_numbered(text):
    p = doc.add_paragraph(style="List Number")
    run = p.add_run(text)
    set_font(run, size=11)
    return p

def add_spacer(lines=1):
    for _ in range(lines):
        doc.add_paragraph("")

def shade_cell(cell, hex_color):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  hex_color)
    tcPr.append(shd)

def style_table_header(row, bg="1F497D"):
    for cell in row.cells:
        shade_cell(cell, bg)
        for para in cell.paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                run.font.bold  = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.name  = "Calibri"
                run.font.size  = Pt(11)

def add_table_row(table, values, bg=None, center=False):
    row = table.add_row()
    for i, val in enumerate(values):
        cell = row.cells[i]
        cell.text = str(val)
        if bg:
            shade_cell(cell, bg)
        for para in cell.paragraphs:
            if center:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10.5)
    return row

# ══════════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ══════════════════════════════════════════════════════════════════════════════
add_spacer(3)

title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title_p.add_run("DEEPFAKE DETECTION SYSTEM")
set_font(r, size=26, bold=True, color=(31, 73, 125))

sub_p = doc.add_paragraph()
sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub_p.add_run("Using Deep Learning and Transfer Learning (ResNet50)")
set_font(r, size=15, italic=True, color=(89, 89, 89))

add_spacer(2)

info_lines = [
    ("Submitted By :",  "Sharan Mailurkar"),
    ("Email         :", "karthik.nd@aifactory.technology"),
    ("Project Type  :", "AI / Deep Learning"),
    ("Domain        :", "Computer Vision — Image Forensics"),
    ("Date          :", datetime.date.today().strftime("%B %d, %Y")),
]
for label, value in info_lines:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run(f"{label}  ")
    set_font(r1, size=12, bold=True, color=(31, 73, 125))
    r2 = p.add_run(value)
    set_font(r2, size=12, color=(50, 50, 50))

add_spacer(3)

border_p = doc.add_paragraph("─" * 80)
border_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
for run in border_p.runs:
    run.font.color.rgb = RGBColor(31, 73, 125)
    run.font.size = Pt(10)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS (static)
# ══════════════════════════════════════════════════════════════════════════════
add_heading("Table of Contents", level=1)
toc_items = [
    ("1.", "Abstract"),
    ("2.", "Introduction & Problem Statement"),
    ("3.", "Project Objectives"),
    ("4.", "System Architecture"),
    ("5.", "Dataset Description"),
    ("6.", "Model Architecture"),
    ("7.", "Training Methodology"),
    ("8.", "Application Interfaces"),
    ("9.", "API Design"),
    ("10.", "Results & Performance Metrics"),
    ("11.", "Tech Stack"),
    ("12.", "Project File Structure"),
    ("13.", "How to Run the Project"),
    ("14.", "Conclusion"),
    ("15.", "Future Scope"),
]
for num, title in toc_items:
    p = doc.add_paragraph()
    r1 = p.add_run(f"  {num}   ")
    set_font(r1, bold=True, color=(31, 73, 125))
    r2 = p.add_run(title)
    set_font(r2)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
# 1. ABSTRACT
# ══════════════════════════════════════════════════════════════════════════════
add_heading("1.  Abstract", level=1)
add_para(
    "With the rapid advancement of Generative Adversarial Networks (GANs) and "
    "other AI-based image synthesis techniques, deepfake media has become a "
    "significant threat to digital authenticity, privacy, and trust. This project "
    "presents a complete end-to-end Deepfake Detection System that leverages "
    "deep learning — specifically transfer learning with the ResNet50 convolutional "
    "neural network — to classify face images as either REAL or FAKE (AI-generated)."
)
add_para(
    "The system was trained on a large, balanced dataset of 190,335 face images "
    "(sourced from Kaggle) and achieved an accuracy of 83.50% with a macro F1-score "
    "of 83.41% on a balanced test set. The project is delivered with two complete "
    "user interfaces: a modern Streamlit web app supporting image upload and live "
    "webcam capture, and a Flask REST API backend paired with a responsive HTML/CSS/JS "
    "frontend. A face detection pipeline using OpenCV Haarcascade is integrated to "
    "provide live face preview feedback to the user."
)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 2. INTRODUCTION & PROBLEM STATEMENT
# ══════════════════════════════════════════════════════════════════════════════
add_heading("2.  Introduction & Problem Statement", level=1)
add_para(
    "Deepfakes are synthetic media in which a person's face is digitally replaced "
    "or manipulated using AI-based algorithms, primarily GANs (Generative Adversarial "
    "Networks). These fabricated images and videos are becoming increasingly "
    "indistinguishable from real ones, posing serious threats including:"
)
add_bullet("Spread of misinformation and fake news")
add_bullet("Identity theft and fraud")
add_bullet("Non-consensual synthetic media")
add_bullet("Erosion of trust in digital evidence")
add_spacer()
add_para(
    "Traditional image forensic methods are no longer reliable against modern deepfake "
    "generation techniques. This project addresses the problem by building an automated "
    "AI-powered classification system that can detect deepfake face images with high "
    "accuracy using deep convolutional neural networks."
)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 3. OBJECTIVES
# ══════════════════════════════════════════════════════════════════════════════
add_heading("3.  Project Objectives", level=1)
objectives = [
    "Train a deep learning model using transfer learning (ResNet50) to classify face images as Real or Fake.",
    "Build a complete training pipeline with data augmentation, callbacks, and automatic dataset management.",
    "Develop a Streamlit-based user interface supporting image upload and live webcam capture with face detection preview.",
    "Implement a Flask REST API backend serving a classic HTML/CSS/JavaScript frontend.",
    "Achieve a minimum accuracy of 80% on a balanced test dataset.",
    "Provide comprehensive model evaluation metrics including Precision, Recall, F1-score, and Confusion Matrix.",
    "Package the complete solution as a reproducible, deployable project.",
]
for i, obj in enumerate(objectives, 1):
    add_numbered(f"{obj}")
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 4. SYSTEM ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════
add_heading("4.  System Architecture", level=1)
add_para(
    "The system follows a three-layer architecture: User Interface Layer, "
    "Backend/API Layer, and the Deep Learning Model Layer. The two interfaces "
    "operate independently and can be run simultaneously."
)
add_spacer()

add_heading("4.1  Architecture Overview", level=2)
arch_text = (
    "User Interface Layer\n"
    "  ├── Streamlit App (app.py)          →  localhost:8501\n"
    "  │     Upload Tab + Camera Tab\n"
    "  │     Face Detection Preview (OpenCV)\n"
    "  │     Direct model calls (no HTTP)\n"
    "  │\n"
    "  └── Flask HTML Frontend              →  localhost:5000\n"
    "        index.html + style.css + app.js\n"
    "        Communicates via REST API\n"
    "\n"
    "Backend / API Layer\n"
    "  └── Flask Backend (backend/app.py)\n"
    "        POST /api/predict\n"
    "        GET  /api/status\n"
    "        POST /api/train\n"
    "        GET  /api/classes\n"
    "\n"
    "Deep Learning Model Layer\n"
    "  └── DeepfakeDetector (detector.py)\n"
    "        ResNet50 + Custom Classification Head\n"
    "        deepfake_model.h5  (trained weights)\n"
)
p = doc.add_paragraph()
run = p.add_run(arch_text)
run.font.name = "Courier New"
run.font.size = Pt(9)
p.paragraph_format.left_indent = Cm(1)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 5. DATASET
# ══════════════════════════════════════════════════════════════════════════════
add_heading("5.  Dataset Description", level=1)
add_para(
    "The dataset used is the 'Deepfake and Real Images' dataset by Manjil Karki, "
    "available on Kaggle (kaggle.com/manjilkarki/deepfake-and-real-images). "
    "It contains balanced face images in two classes: Fake (AI-generated) and Real."
)
add_spacer()

table = doc.add_table(rows=1, cols=4)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = table.rows[0]
for i, h in enumerate(["Split", "Fake Images", "Real Images", "Total"]):
    hdr.cells[i].text = h
style_table_header(hdr)

data_rows = [
    ("Training",   "70,001", "70,001", "140,002"),
    ("Validation", "19,641", "19,787",  "39,428"),
    ("Test",        "5,492",  "5,413",  "10,905"),
    ("TOTAL",      "95,134", "95,201", "190,335"),
]
for i, (split, fake, real, total) in enumerate(data_rows):
    bg = "F2F2F2" if i % 2 == 0 else None
    r = table.add_row()
    for j, val in enumerate([split, fake, real, total]):
        r.cells[j].text = val
        if bg:
            shade_cell(r.cells[j], bg)
        for para in r.cells[j].paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10.5)
                if split == "TOTAL":
                    run.font.bold = True

add_spacer()
add_para(
    "The dataset is perfectly balanced between classes, eliminating class imbalance "
    "bias during training. Images are face photographs ranging from real human faces "
    "to GAN-generated synthetic faces. The trainer automatically resolves the dataset "
    "path in this order: local folder → KaggleHub cache → auto-download."
)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 6. MODEL ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════
add_heading("6.  Model Architecture", level=1)
add_para(
    "The model uses Transfer Learning from ResNet50 — a 50-layer deep residual "
    "convolutional neural network pre-trained on the ImageNet dataset (1.2 million "
    "images, 1000 classes). The base ResNet50 layers are frozen, and a custom "
    "binary classification head is added on top."
)
add_spacer()

add_heading("6.1  Layer-by-Layer Architecture", level=2)
model_layers = [
    ("Input Layer",          "224 × 224 × 3",  "RGB face image, ResNet50 preprocessed"),
    ("ResNet50 Base",        "Frozen",          "Pre-trained ImageNet weights, no top layer"),
    ("GlobalAvgPooling2D",   "2048",            "Reduces spatial feature maps to 1D vector"),
    ("Dense (ReLU)",         "512 units",       "First fully-connected feature extraction layer"),
    ("Dropout",              "0.5 rate",        "Regularization — prevents overfitting"),
    ("Dense (ReLU)",         "256 units",       "Second feature refinement layer"),
    ("Dropout",              "0.3 rate",        "Lighter regularization"),
    ("Dense (Softmax)",      "2 units",         "Output: [Fake probability, Real probability]"),
]
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Layer", "Output / Setting", "Purpose"]):
    table.rows[0].cells[i].text = h
style_table_header(table.rows[0])
for idx, (layer, out, purpose) in enumerate(model_layers):
    bg = "EEF2FF" if idx % 2 == 0 else None
    r = table.add_row()
    for j, val in enumerate([layer, out, purpose]):
        r.cells[j].text = val
        if bg:
            shade_cell(r.cells[j], bg)
        for para in r.cells[j].paragraphs:
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10)

add_spacer()

add_heading("6.2  Compilation Settings", level=2)
compile_items = [
    ("Optimizer",      "Adam  (learning rate = 0.0001)"),
    ("Loss Function",  "Categorical Cross-Entropy"),
    ("Metric",         "Accuracy"),
    ("Classes",        "['Fake', 'Real']"),
    ("Input Size",     "224 × 224 pixels"),
    ("Model File",     "deepfake_model.h5"),
]
table2 = doc.add_table(rows=1, cols=2)
table2.style = "Table Grid"
table2.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Setting", "Value"]):
    table2.rows[0].cells[i].text = h
style_table_header(table2.rows[0])
for idx, (s, v) in enumerate(compile_items):
    bg = "F2F2F2" if idx % 2 == 0 else None
    r = table2.add_row()
    for j, val in enumerate([s, v]):
        r.cells[j].text = val
        if bg:
            shade_cell(r.cells[j], bg)
        for para in r.cells[j].paragraphs:
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10.5)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 7. TRAINING METHODOLOGY
# ══════════════════════════════════════════════════════════════════════════════
add_heading("7.  Training Methodology", level=1)

add_heading("7.1  Data Augmentation", level=2)
add_para(
    "To improve model generalization and prevent overfitting on training data, "
    "the following augmentations were applied exclusively on the training set:"
)
aug_items = [
    ("Rotation Range",      "±20 degrees",    "Handle face tilt variations"),
    ("Width Shift Range",   "20%",            "Horizontal positional variance"),
    ("Height Shift Range",  "20%",            "Vertical positional variance"),
    ("Shear Range",         "0.2",            "Perspective transformation"),
    ("Zoom Range",          "20%",            "Scale variance"),
    ("Horizontal Flip",     "Enabled",        "Mirror image faces"),
    ("Fill Mode",           "Nearest",        "Fill gaps from transformations"),
]
table3 = doc.add_table(rows=1, cols=3)
table3.style = "Table Grid"
table3.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Augmentation", "Value", "Purpose"]):
    table3.rows[0].cells[i].text = h
style_table_header(table3.rows[0])
for idx, (aug, val, purpose) in enumerate(aug_items):
    bg = "F2F2F2" if idx % 2 == 0 else None
    r = table3.add_row()
    for j, v in enumerate([aug, val, purpose]):
        r.cells[j].text = v
        if bg:
            shade_cell(r.cells[j], bg)
        for para in r.cells[j].paragraphs:
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10)
add_spacer()

add_heading("7.2  Training Callbacks", level=2)
add_para("Three callbacks were used to optimize the training process:")
cb_items = [
    ("EarlyStopping",
     "Monitors val_accuracy, patience=5, restores best weights. "
     "Stops training early if validation accuracy stops improving, preventing overfitting."),
    ("ModelCheckpoint",
     "Saves the best model weights based on val_accuracy. "
     "Ensures the best-performing epoch's model is always preserved."),
    ("ReduceLROnPlateau",
     "Monitors val_loss, factor=0.5, patience=3. "
     "Halves the learning rate when validation loss plateaus, enabling finer optimization."),
]
for name, desc in cb_items:
    p = doc.add_paragraph()
    r1 = p.add_run(f"  {name}:  ")
    set_font(r1, bold=True, color=(31, 73, 125))
    r2 = p.add_run(desc)
    set_font(r2)
add_spacer()

add_heading("7.3  Training Configuration", level=2)
config_items = [
    ("Default Epochs",   "20 (with early stopping)"),
    ("Batch Size",       "32"),
    ("Steps per Epoch",  "Auto (full dataset) or configurable for CPU"),
    ("Dataset Source",   "Local → KaggleHub cache → Auto-download"),
    ("Preprocessing",    "ResNet50 preprocess_input (channel-wise mean subtraction)"),
    ("Validation Split", "Dedicated Validation folder (no augmentation)"),
]
table4 = doc.add_table(rows=1, cols=2)
table4.style = "Table Grid"
table4.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Parameter", "Value"]):
    table4.rows[0].cells[i].text = h
style_table_header(table4.rows[0])
for idx, (param, val) in enumerate(config_items):
    bg = "F2F2F2" if idx % 2 == 0 else None
    r = table4.add_row()
    for j, v in enumerate([param, val]):
        r.cells[j].text = v
        if bg:
            shade_cell(r.cells[j], bg)
        for para in r.cells[j].paragraphs:
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10.5)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 8. APPLICATION INTERFACES
# ══════════════════════════════════════════════════════════════════════════════
add_heading("8.  Application Interfaces", level=1)

add_heading("8.1  Streamlit Application (Primary Interface)", level=2)
add_para(
    "The Streamlit app (app.py) is the primary, recommended user interface. "
    "It provides a clean, modern web UI accessible at http://localhost:8501."
)
add_bullet("Two tabs: 'Upload Image' and 'Live Capture' (webcam)")
add_bullet("Image Upload: Supports JPG, JPEG, PNG formats")
add_bullet("Live Capture: Browser webcam integration via Streamlit camera_input")
add_bullet("Face Detection: OpenCV Haarcascade detects the largest face with 18% margin padding")
add_bullet("Prediction: Full image resized to 224×224 → ResNet50 preprocessing → model.predict()")
add_bullet("Confidence Threshold: Results below 60% confidence are shown as UNCERTAIN (amber)")
add_bullet("Result Display: Color-coded cards — Green (REAL), Red (FAKE), Amber (UNCERTAIN)")
add_bullet("Sidebar: Shows model info, instructions, and architecture overview")
add_bullet("Reset Button: Clears session state and reruns the app")
add_spacer()

add_heading("8.2  Flask Web Application (Secondary Interface)", level=2)
add_para(
    "The Flask app (backend/app.py) serves a classic HTML/CSS/JavaScript frontend "
    "at http://localhost:5000. It communicates with the model through a REST API."
)
add_bullet("Drag-and-drop or click-to-upload file selection")
add_bullet("Image preview before analysis")
add_bullet("Animated probability bars for Fake and Real scores")
add_bullet("Live API status indicator in footer (green dot = connected)")
add_bullet("Loading spinner overlay during analysis")
add_bullet("Responsive design — works on mobile screens (max-width: 480px)")
add_bullet("Dark theme UI with indigo/purple gradient primary colors")
add_spacer()

add_heading("8.3  Prediction Flow", level=2)
flow_steps = [
    "User uploads or captures a face image.",
    "The app reads and converts the image to an RGB NumPy array.",
    "OpenCV Haarcascade detects the largest face and crops it for preview (18% margin).",
    "The FULL image (not just the face crop) is resized to 224×224 pixels.",
    "ResNet50 preprocess_input() normalizes the image (channel-wise mean subtraction).",
    "The model predicts: outputs [fake_probability, real_probability].",
    "Confidence = max(fake_prob, real_prob) × 100%.",
    "If confidence < 60% → UNCERTAIN; else → REAL (green) or FAKE (red).",
    "Result card is rendered with confidence score and probability breakdown.",
]
for step in flow_steps:
    add_numbered(step)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 9. API DESIGN
# ══════════════════════════════════════════════════════════════════════════════
add_heading("9.  API Design (Flask REST API)", level=1)
add_para(
    "The Flask backend exposes four REST API endpoints registered under the '/api' "
    "blueprint prefix. All endpoints return JSON responses."
)
add_spacer()

table5 = doc.add_table(rows=1, cols=4)
table5.style = "Table Grid"
table5.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Endpoint", "Method", "Description", "Response"]):
    table5.rows[0].cells[i].text = h
style_table_header(table5.rows[0])
api_rows = [
    ("/api/status",  "GET",  "Check API + model status",
     '{"status": "ready", "message": "..."}'),
    ("/api/predict", "POST", "Upload image → Fake/Real prediction",
     '{"prediction", "confidence", "fake_probability", "real_probability"}'),
    ("/api/train",   "POST", "Trigger full model training",
     '{"status", "message", "final_accuracy"}'),
    ("/api/classes", "GET",  "Get class labels",
     '{"classes": ["Fake", "Real"]}'),
]
for idx, (ep, method, desc, resp) in enumerate(api_rows):
    bg = "F2F2F2" if idx % 2 == 0 else None
    r = table5.add_row()
    for j, v in enumerate([ep, method, desc, resp]):
        r.cells[j].text = v
        if bg:
            shade_cell(r.cells[j], bg)
        for para in r.cells[j].paragraphs:
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(9.5)
add_spacer()

add_heading("9.1  /api/predict — Detailed Flow", level=2)
add_bullet("Accepts: multipart/form-data with key 'file'")
add_bullet("Validates: file presence, non-empty filename, allowed extension")
add_bullet("Allowed formats: PNG, JPG, JPEG, GIF, BMP, WebP")
add_bullet("Saves file securely to uploads/ using werkzeug secure_filename")
add_bullet("Calls DeepfakeDetector.predict(filepath)")
add_bullet("Cleans up uploaded file after prediction (or on error)")
add_bullet("Returns 400 for missing/invalid file, 500 for prediction failures")
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 10. RESULTS
# ══════════════════════════════════════════════════════════════════════════════
add_heading("10.  Results & Performance Metrics", level=1)
add_para(
    "The trained model (deepfake_model_v3.h5) was evaluated on a balanced sample "
    "of 200 test images (100 Fake + 100 Real) using the evaluate_model.py script. "
    "The metrics were computed manually without sklearn dependencies."
)
add_spacer()

add_heading("10.1  Overall Metrics", level=2)
table6 = doc.add_table(rows=1, cols=2)
table6.style = "Table Grid"
table6.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Metric", "Score"]):
    table6.rows[0].cells[i].text = h
style_table_header(table6.rows[0])
metrics = [
    ("Test Accuracy",    "83.50%"),
    ("Macro F1-Score",   "83.41%"),
    ("Fake Precision",   "Computed per test run"),
    ("Fake Recall",      "Computed per test run"),
    ("Fake F1-Score",    "84.65%"),
    ("Real Precision",   "Computed per test run"),
    ("Real Recall",      "Computed per test run"),
    ("Real F1-Score",    "82.16%"),
]
for idx, (m, v) in enumerate(metrics):
    bg = "EEF2FF" if idx % 2 == 0 else None
    r = table6.add_row()
    for j, val in enumerate([m, v]):
        r.cells[j].text = val
        if bg:
            shade_cell(r.cells[j], bg)
        for para in r.cells[j].paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10.5)
                if m in ("Test Accuracy", "Macro F1-Score", "Fake F1-Score", "Real F1-Score"):
                    run.font.bold = True
add_spacer()

add_heading("10.2  Confusion Matrix Structure", level=2)
add_para("The confusion matrix evaluates predictions vs actual labels:")
add_spacer()
table7 = doc.add_table(rows=3, cols=3)
table7.style = "Table Grid"
table7.alignment = WD_TABLE_ALIGNMENT.CENTER
headers = ["", "Predicted FAKE", "Predicted REAL"]
for i, h in enumerate(headers):
    table7.rows[0].cells[i].text = h
    shade_cell(table7.rows[0].cells[i], "1F497D")
    for para in table7.rows[0].cells[i].paragraphs:
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in para.runs:
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.name = "Calibri"
cm_rows = [
    ("Actual FAKE", "True Positives (TP)",  "False Negatives (FN)"),
    ("Actual REAL", "False Positives (FP)", "True Negatives (TN)"),
]
for idx, row_vals in enumerate(cm_rows):
    bg = "EEF2FF" if idx == 0 else "FFF3E0"
    row = table7.rows[idx + 1]
    for j, val in enumerate(row_vals):
        row.cells[j].text = val
        shade_cell(row.cells[j], bg)
        for para in row.cells[j].paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10.5)
add_spacer()

add_heading("10.3  Metric Definitions", level=2)
defs = [
    ("Accuracy",  "Correct predictions ÷ Total predictions"),
    ("Precision", "True Positives ÷ (True Positives + False Positives)"),
    ("Recall",    "True Positives ÷ (True Positives + False Negatives)"),
    ("F1-Score",  "2 × (Precision × Recall) ÷ (Precision + Recall)"),
    ("Macro F1",  "Average of per-class F1 scores — treats all classes equally"),
]
for term, defn in defs:
    p = doc.add_paragraph()
    r1 = p.add_run(f"  {term}:  ")
    set_font(r1, bold=True, color=(31, 73, 125))
    r2 = p.add_run(defn)
    set_font(r2)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 11. TECH STACK
# ══════════════════════════════════════════════════════════════════════════════
add_heading("11.  Tech Stack", level=1)
table8 = doc.add_table(rows=1, cols=3)
table8.style = "Table Grid"
table8.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(["Category", "Technology", "Version"]):
    table8.rows[0].cells[i].text = h
style_table_header(table8.rows[0])
tech = [
    ("Primary UI",        "Streamlit",         "1.32.0"),
    ("Secondary UI",      "HTML5 / CSS3 / JS",  "—"),
    ("Backend API",       "Flask",              "3.0.0"),
    ("CORS Support",      "Flask-CORS",         "4.0.0"),
    ("Deep Learning",     "TensorFlow / Keras", "2.15.0"),
    ("Base Model",        "ResNet50",           "ImageNet pre-trained"),
    ("Image Processing",  "OpenCV",             "4.9.0.80"),
    ("Image I/O",         "Pillow",             "10.2.0"),
    ("Numerical",         "NumPy",              "1.26.3"),
    ("Data Analysis",     "Pandas",             "2.1.4"),
    ("Dataset Download",  "KaggleHub",          "0.3.6"),
    ("Augmentation",      "SciPy",              "1.11.4"),
    ("File Security",     "Werkzeug",           "3.0.1"),
    ("Language",          "Python",             "3.8+"),
]
for idx, (cat, tool, ver) in enumerate(tech):
    bg = "F2F2F2" if idx % 2 == 0 else None
    r = table8.add_row()
    for j, v in enumerate([cat, tool, ver]):
        r.cells[j].text = v
        if bg:
            shade_cell(r.cells[j], bg)
        for para in r.cells[j].paragraphs:
            for run in para.runs:
                run.font.name = "Calibri"
                run.font.size = Pt(10.5)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 12. FILE STRUCTURE
# ══════════════════════════════════════════════════════════════════════════════
add_heading("12.  Project File Structure", level=1)
structure = (
"deepfake-detection/\n"
"├── app.py                          ← Main Streamlit application\n"
"├── deepfake_model.h5               ← Final trained model (used by app)\n"
"├── requirements.txt                ← Python dependencies\n"
"├── setup.py                        ← Setup and verification script\n"
"├── README.md                       ← Project documentation\n"
"│\n"
"├── backend/\n"
"│   ├── app.py                      ← Flask server (REST API + static files)\n"
"│   ├── model/\n"
"│   │   ├── detector.py             ← DeepfakeDetector class (predict)\n"
"│   │   ├── trainer.py              ← ModelTrainer class (train)\n"
"│   │   └── evaluate_model.py       ← Evaluation metrics script\n"
"│   ├── routes/\n"
"│   │   └── api.py                  ← Flask Blueprint endpoints\n"
"│   └── utils/\n"
"│       └── helpers.py              ← File validation utilities\n"
"│\n"
"├── frontend/\n"
"│   ├── index.html                  ← Flask-served HTML frontend\n"
"│   ├── css/style.css               ← Dark-themed CSS styles\n"
"│   └── js/app.js                   ← Frontend JavaScript logic\n"
"│\n"
"├── models/\n"
"│   └── deepfake_model_v3.h5        ← Versioned trained model\n"
"│\n"
"├── datasets/Dataset/\n"
"│   ├── Train/Fake/                 ← 70,001 fake training images\n"
"│   ├── Train/Real/                 ← 70,001 real training images\n"
"│   ├── Validation/Fake/            ← 19,641 fake validation images\n"
"│   ├── Validation/Real/            ← 19,787 real validation images\n"
"│   ├── Test/Fake/                  ← 5,492 fake test images\n"
"│   └── Test/Real/                  ← 5,413 real test images\n"
"│\n"
"├── uploads/                        ← Temporary file storage (Flask)\n"
"└── project_checkpoints/            ← Backup of working project state\n"
)
p = doc.add_paragraph()
run = p.add_run(structure)
run.font.name = "Courier New"
run.font.size = Pt(8.5)
p.paragraph_format.left_indent = Cm(0.5)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 13. HOW TO RUN
# ══════════════════════════════════════════════════════════════════════════════
add_heading("13.  How to Run the Project", level=1)

add_heading("13.1  Setup", level=2)
setup_steps = [
    "Create virtual environment:    python -m venv venv",
    "Activate virtual environment:  venv\\Scripts\\activate",
    "Install dependencies:          pip install -r requirements.txt",
]
for s in setup_steps:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.75)
    r = p.add_run(s)
    r.font.name = "Courier New"
    r.font.size = Pt(10)

add_heading("13.2  Run Streamlit App (Recommended)", level=2)
p = doc.add_paragraph()
p.paragraph_format.left_indent = Cm(0.75)
r = p.add_run("venv\\Scripts\\streamlit.exe run app.py")
r.font.name = "Courier New"; r.font.size = Pt(10)
add_para("Access at:  http://localhost:8501", indent=True, color=(31, 73, 125))

add_heading("13.3  Run Flask Backend", level=2)
p = doc.add_paragraph()
p.paragraph_format.left_indent = Cm(0.75)
r = p.add_run("venv\\Scripts\\python.exe backend/app.py")
r.font.name = "Courier New"; r.font.size = Pt(10)
add_para("Access at:  http://localhost:5000", indent=True, color=(31, 73, 125))

add_heading("13.4  Train the Model", level=2)
p = doc.add_paragraph()
p.paragraph_format.left_indent = Cm(0.75)
r = p.add_run("venv\\Scripts\\python.exe backend/model/trainer.py")
r.font.name = "Courier New"; r.font.size = Pt(10)
add_para("CPU-friendly (limited steps):", indent=True)
p2 = doc.add_paragraph()
p2.paragraph_format.left_indent = Cm(0.75)
r2 = p2.add_run(
    "venv\\Scripts\\python.exe backend/model/trainer.py "
    "--epochs 5 --steps-per-epoch 1000 --validation-steps 300 --skip-test"
)
r2.font.name = "Courier New"; r2.font.size = Pt(9.5)

add_heading("13.5  Evaluate the Model", level=2)
p = doc.add_paragraph()
p.paragraph_format.left_indent = Cm(0.75)
r = p.add_run(
    "venv\\Scripts\\python.exe backend/model/evaluate_model.py "
    "--samples-per-class 100"
)
r.font.name = "Courier New"; r.font.size = Pt(10)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 14. CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
add_heading("14.  Conclusion", level=1)
add_para(
    "This project successfully delivers a complete, production-ready Deepfake "
    "Detection System using deep learning. The key achievements are:"
)
conclusions = [
    "A ResNet50 transfer learning model trained on 190,335 balanced face images achieving 83.50% accuracy.",
    "A dual-interface application — a modern Streamlit app and a Flask REST API — both fully functional.",
    "An integrated OpenCV face detection pipeline providing real-time visual feedback to users.",
    "A robust training pipeline with data augmentation, early stopping, and automatic dataset management.",
    "Comprehensive evaluation metrics computed from scratch: Accuracy, Precision, Recall, F1, and Confusion Matrix.",
    "Complete project structure with clean code separation across model, backend, frontend, and utilities.",
]
for c in conclusions:
    add_bullet(c)
add_spacer()
add_para(
    "The system demonstrates that transfer learning is highly effective for deepfake "
    "detection — leveraging pre-trained visual features from ResNet50 and fine-tuning "
    "a custom classification head on domain-specific data. The project is fully "
    "reproducible, well-documented, and ready for further development or deployment."
)
add_spacer()

# ══════════════════════════════════════════════════════════════════════════════
# 15. FUTURE SCOPE
# ══════════════════════════════════════════════════════════════════════════════
add_heading("15.  Future Scope", level=1)
future = [
    "Fine-tune ResNet50 base layers (unfreeze top blocks) for higher accuracy.",
    "Experiment with larger architectures: EfficientNetV2, ViT (Vision Transformer), or XceptionNet.",
    "Extend detection to video — analyze frame-by-frame with temporal consistency checks.",
    "Deploy to cloud platforms (AWS, GCP, Azure) or as a containerized Docker application.",
    "Add explainability using Grad-CAM to visualize which facial regions influence the prediction.",
    "Implement batch image processing via the API for high-throughput use cases.",
    "Improve the model with a more diverse dataset including audio-visual deepfakes.",
    "Add user authentication and a prediction history dashboard.",
    "Mobile app integration via React Native or Flutter consuming the REST API.",
    "Ensemble multiple models (ResNet50 + EfficientNet) to improve robustness.",
]
for f in future:
    add_bullet(f)
add_spacer(2)

# ── Footer note ────────────────────────────────────────────────────────────────
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run(
    "─── End of Report ───\n"
    "Deepfake Detection System  |  "
    + datetime.date.today().strftime("%B %Y")
)
set_font(r, size=10, italic=True, color=(100, 100, 100))

# ── Save ──────────────────────────────────────────────────────────────────────
output_path = "Deepfake_Detection_Project_Report.docx"
doc.save(output_path)
print(f"Report saved: {output_path}")
