from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
OUTPUT_PDF = ROOT / "Deepfake_Detection_Project_Report.pdf"


BLUE = colors.HexColor("#234B7A")
TEAL = colors.HexColor("#178B8F")
DARK = colors.HexColor("#172033")
MUTED = colors.HexColor("#536171")
LIGHT = colors.HexColor("#F4F7FB")
BORDER = colors.HexColor("#D8E0EA")
GREEN = colors.HexColor("#1E9B63")
RED = colors.HexColor("#C43D3D")
AMBER = colors.HexColor("#D08B20")


def register_fonts():
    font_dir = Path("C:/Windows/Fonts")
    for name, filename in {
        "Body": "arial.ttf",
        "Body-Bold": "arialbd.ttf",
        "Body-Italic": "ariali.ttf",
        "Mono": "consola.ttf",
    }.items():
        path = font_dir / filename
        if path.exists():
            pdfmetrics.registerFont(TTFont(name, str(path)))


class ProjectDoc(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(
            filename,
            pagesize=A4,
            leftMargin=0.68 * inch,
            rightMargin=0.68 * inch,
            topMargin=0.62 * inch,
            bottomMargin=0.56 * inch,
        )
        frame = Frame(
            self.leftMargin,
            self.bottomMargin,
            self.width,
            self.height,
            id="main",
        )
        self.addPageTemplates(
            [
                PageTemplate(id="main", frames=[frame], onPage=self.footer),
            ]
        )

    def footer(self, canvas, doc):
        if doc.page == 1:
            return
        canvas.saveState()
        canvas.setStrokeColor(BORDER)
        canvas.line(doc.leftMargin, 0.43 * inch, A4[0] - doc.rightMargin, 0.43 * inch)
        canvas.setFont("Body", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(doc.leftMargin, 0.26 * inch, "Deepfake Detection System - Project Report")
        canvas.drawRightString(A4[0] - doc.rightMargin, 0.26 * inch, f"Page {doc.page}")
        canvas.restoreState()


def styles():
    base = getSampleStyleSheet()
    return {
        "cover_kicker": ParagraphStyle(
            "cover_kicker",
            parent=base["Normal"],
            fontName="Body-Bold",
            fontSize=16,
            leading=20,
            alignment=TA_CENTER,
            textColor=BLUE,
            spaceAfter=22,
        ),
        "cover_title": ParagraphStyle(
            "cover_title",
            parent=base["Title"],
            fontName="Body-Bold",
            fontSize=28,
            leading=34,
            alignment=TA_CENTER,
            textColor=DARK,
            spaceAfter=10,
        ),
        "cover_subtitle": ParagraphStyle(
            "cover_subtitle",
            parent=base["Normal"],
            fontName="Body",
            fontSize=13,
            leading=18,
            alignment=TA_CENTER,
            textColor=MUTED,
            spaceAfter=26,
        ),
        "cover_tags": ParagraphStyle(
            "cover_tags",
            parent=base["Normal"],
            fontName="Body-Bold",
            fontSize=10,
            leading=14,
            alignment=TA_CENTER,
            textColor=TEAL,
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Body-Bold",
            fontSize=18,
            leading=23,
            textColor=BLUE,
            spaceBefore=8,
            spaceAfter=10,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Body-Bold",
            fontSize=13,
            leading=17,
            textColor=DARK,
            spaceBefore=9,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["BodyText"],
            fontName="Body",
            fontSize=9.7,
            leading=14.3,
            textColor=colors.HexColor("#202B3C"),
            spaceAfter=7,
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["BodyText"],
            fontName="Body",
            fontSize=8.6,
            leading=11.5,
            textColor=colors.HexColor("#293548"),
            spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["BodyText"],
            fontName="Body",
            fontSize=9.4,
            leading=13.3,
            leftIndent=14,
            firstLineIndent=-8,
            textColor=colors.HexColor("#202B3C"),
            spaceAfter=4,
        ),
        "caption": ParagraphStyle(
            "caption",
            parent=base["BodyText"],
            fontName="Body-Italic",
            fontSize=8,
            leading=10.5,
            alignment=TA_CENTER,
            textColor=MUTED,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "cell": ParagraphStyle(
            "cell",
            parent=base["BodyText"],
            fontName="Body",
            fontSize=8.1,
            leading=10.1,
            textColor=colors.HexColor("#1E293B"),
        ),
        "cell_bold": ParagraphStyle(
            "cell_bold",
            parent=base["BodyText"],
            fontName="Body-Bold",
            fontSize=8.2,
            leading=10.2,
            textColor=colors.white,
        ),
        "box": ParagraphStyle(
            "box",
            parent=base["BodyText"],
            fontName="Body-Bold",
            fontSize=8.5,
            leading=10.5,
            alignment=TA_CENTER,
            textColor=colors.white,
        ),
        "code": ParagraphStyle(
            "code",
            parent=base["Code"],
            fontName="Mono",
            fontSize=7.4,
            leading=9.2,
            textColor=colors.HexColor("#1F2937"),
            backColor=colors.HexColor("#F6F8FA"),
            borderColor=BORDER,
            borderWidth=0.4,
            borderPadding=6,
            spaceAfter=8,
        ),
    }


S = None


def p(text, style="body"):
    return Paragraph(text, S[style])


def bullet(text):
    return p("- " + text, "bullet")


def section(title):
    return [p(title, "h1")]


def table(rows, widths=None, header=True):
    data = []
    for r, row in enumerate(rows):
        st = "cell_bold" if header and r == 0 else "cell"
        data.append([Paragraph(str(cell), S[st]) for cell in row])
    t = Table(data, colWidths=widths, hAlign="LEFT", repeatRows=1 if header else 0)
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), BLUE))
    t.setStyle(TableStyle(commands))
    return t


def flow_diagram(items, colors_list=None, width=1.32 * inch):
    colors_list = colors_list or [BLUE, TEAL, GREEN, AMBER, RED]
    row = []
    for i, item in enumerate(items):
        row.append(Paragraph(item, S["box"]))
        if i != len(items) - 1:
            row.append(Paragraph("->", S["small"]))
    col_widths = []
    for i in range(len(row)):
        col_widths.append(width if i % 2 == 0 else 0.22 * inch)
    t = Table([row], colWidths=col_widths, hAlign="CENTER")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    box_index = 0
    for i in range(len(row)):
        if i % 2 == 0:
            commands.extend(
                [
                    ("BACKGROUND", (i, 0), (i, 0), colors_list[box_index % len(colors_list)]),
                    ("BOX", (i, 0), (i, 0), 0.4, colors.white),
                ]
            )
            box_index += 1
    t.setStyle(TableStyle(commands))
    return t


def cover():
    return [
        Spacer(1, 1.1 * inch),
        p("P R O J E C T  R E P O R T", "cover_kicker"),
        p("Deepfake Detection System", "cover_title"),
        p("AI-Powered Image Authenticity Verification", "cover_subtitle"),
        p(
            "Computer Vision  |  Transfer Learning  |  Face Detection  |  Web Application  |  REST API",
            "cover_tags",
        ),
        Spacer(1, 0.55 * inch),
        table(
            [
                ["Prepared by", "Sharan Mailurkar"],
                ["Project Type", "Full-Stack AI Application"],
                ["Domain", "Computer Vision / Digital Media Forensics"],
                ["Model", "ResNet50 Transfer Learning"],
                ["Final Output", "PDF Project Report"],
            ],
            widths=[1.65 * inch, 4.4 * inch],
            header=False,
        ),
    ]


def build_story():
    story = []
    story.extend(cover())
    story.append(PageBreak())

    story.extend(section("Abstract"))
    story.append(
        p(
            "The Deepfake Detection System is a full-stack AI project that classifies face images as Real or Fake. "
            "It combines a trained TensorFlow/Keras ResNet50 transfer-learning model with Streamlit, Flask REST APIs, "
            "and a classic HTML/CSS/JavaScript frontend. The system accepts uploaded or camera-captured images, "
            "preprocesses them into the required model format, and returns a prediction with confidence and class probabilities."
        )
    )
    story.append(
        p(
            "The project demonstrates an end-to-end computer vision workflow: dataset preparation, image augmentation, "
            "model training, model evaluation, API integration, frontend interaction, and final reporting. The selected model "
            "achieved 83.50% accuracy and 83.41% macro F1-score on a balanced test sample of 200 images."
        )
    )
    story.append(p("What makes this project distinctive", "h2"))
    story.append(
        p(
            "A complete AI application rather than only a notebook: the same trained model is exposed through a polished "
            "Streamlit app, a Flask API, and a browser frontend, making the project suitable for demonstration, integration, "
            "and future extension."
        )
    )
    story.append(p("Problem Statement", "h2"))
    for item in [
        "AI-generated faces and manipulated media can damage privacy, trust, and digital security.",
        "Manual verification of suspicious images is slow and inconsistent.",
        "Many simple demos stop at model training and do not provide usable interfaces.",
        "Users need confidence scores, not only a forced Real/Fake label.",
    ]:
        story.append(bullet(item))
    story.append(p("Our Response", "h2"))
    story.append(
        p(
            "This project provides a practical detection system that uses transfer learning for image classification, "
            "face detection for preview, confidence-based result display, and REST endpoints for integration."
        )
    )
    story.append(p("Objectives", "h2"))
    story.append(
        table(
            [
                ["Goal", "Description"],
                ["Image Classification", "Predict whether a face image is Real or Fake."],
                ["Confidence Scoring", "Return Fake and Real probabilities with the final decision."],
                ["Interactive Use", "Support upload and webcam capture through Streamlit."],
                ["API Integration", "Expose prediction through Flask REST endpoints."],
                ["Training Pipeline", "Train and evaluate a ResNet50-based deep learning model."],
                ["Documentation", "Deliver a complete report with architecture, workflow, and deployment steps."],
            ],
            widths=[1.8 * inch, 4.8 * inch],
        )
    )
    story.append(PageBreak())

    story.extend(section("System Architecture Overview"))
    story.append(
        p(
            "The project is organized into five practical layers: presentation, API, model, training, and storage. "
            "Each layer has a clear responsibility, so the user interface can evolve independently from the model and backend."
        )
    )
    story.append(
        flow_diagram(
            ["User Image", "UI Layer", "Flask / Streamlit", "ResNet50 Model", "Prediction"],
            [BLUE, TEAL, GREEN, AMBER, RED],
        )
    )
    story.append(p("Figure 1 - End-to-end architecture from image input to prediction output.", "caption"))
    story.append(
        table(
            [
                ["Layer", "Project Components", "Purpose"],
                ["Presentation", "Streamlit app, HTML/CSS/JS frontend", "Collect images and show results."],
                ["API", "Flask app, API blueprint", "Provide status, prediction, training, and class endpoints."],
                ["Model", "DeepfakeDetector, Keras .h5 model", "Preprocess images and classify Real/Fake."],
                ["Training", "trainer.py, evaluate_model.py", "Train, save, and evaluate model versions."],
                ["Storage", "datasets/, uploads/, deepfake_model.h5", "Hold dataset splits, temporary uploads, and trained models."],
            ],
            widths=[1.15 * inch, 2.35 * inch, 3.1 * inch],
        )
    )
    story.append(p("Project Structure", "h2"))
    story.append(
        Preformatted(
            """deepfack detection/
|-- app.py                         Streamlit main app
|-- deepfake_model.h5              Final model used for prediction
|-- backend/
|   |-- app.py                     Flask server
|   |-- routes/api.py              REST API endpoints
|   |-- model/detector.py          Inference logic
|   |-- model/trainer.py           Training pipeline
|   |-- model/evaluate_model.py    Evaluation metrics
|-- frontend/
|   |-- index.html                 Browser UI
|   |-- css/style.css              Styling
|   |-- js/app.js                  API interaction
|-- datasets/Dataset/              Train, Validation, Test folders
|-- models/deepfake_model_v3.h5     Versioned selected model""",
            S["code"],
        )
    )
    story.append(PageBreak())

    story.extend(section("Module 1 - Streamlit Detection App"))
    story.append(
        p(
            "The Streamlit app is the primary user interface. It is designed for direct project demonstration because it "
            "supports both image upload and live webcam capture in a single screen."
        )
    )
    for item in [
        "Uploads JPG, JPEG, or PNG images.",
        "Captures live images using the browser camera.",
        "Uses OpenCV Haarcascade to detect and preview the largest face.",
        "Uses the full resized image for model prediction to match the training distribution.",
        "Shows Real, Fake, or Uncertain based on a 60% confidence threshold.",
        "Displays Fake and Real probabilities as user-friendly result metrics.",
    ]:
        story.append(bullet(item))
    story.append(p("Streamlit Prediction Flow", "h2"))
    story.append(
        flow_diagram(
            ["Upload / Camera", "RGB Convert", "Face Preview", "224x224 Resize", "Model Predict"],
            [BLUE, TEAL, GREEN, AMBER, RED],
        )
    )
    story.append(p("Figure 2 - Streamlit image processing and prediction workflow.", "caption"))
    story.append(
        table(
            [
                ["Function", "Role"],
                ["load_model()", "Loads and caches deepfake_model.h5."],
                ["detect_and_crop_face()", "Finds the largest face for preview."],
                ["preprocess_image()", "Converts image to the ResNet50 input format."],
                ["predict_image()", "Runs inference and formats prediction probabilities."],
                ["render_result()", "Displays result card, confidence, and class probabilities."],
            ],
            widths=[2.1 * inch, 4.5 * inch],
        )
    )
    story.append(PageBreak())

    story.extend(section("Module 2 - Flask API and Web Frontend"))
    story.append(
        p(
            "The Flask backend exposes the trained model as a REST service. This makes the detector usable by the bundled "
            "HTML frontend and by any external client that can send an image through multipart/form-data."
        )
    )
    story.append(p("Backend API Surface", "h2"))
    story.append(
        table(
            [
                ["Endpoint", "Method", "Purpose"],
                ["/api/status", "GET", "Checks whether the API and model are available."],
                ["/api/predict", "POST", "Accepts an image and returns Real/Fake prediction JSON."],
                ["/api/classes", "GET", "Returns available class labels: Fake and Real."],
                ["/api/train", "POST", "Triggers model training through ModelTrainer."],
            ],
            widths=[1.55 * inch, 0.9 * inch, 4.15 * inch],
        )
    )
    story.append(p("API Prediction Flow", "h2"))
    story.append(
        flow_diagram(
            ["POST Image", "Validate File", "Save Temp", "Detector", "JSON Result"],
            [BLUE, TEAL, GREEN, AMBER, RED],
        )
    )
    story.append(p("Figure 3 - REST API prediction pipeline.", "caption"))
    story.append(p("Frontend Behavior", "h2"))
    for item in [
        "The HTML frontend checks API availability using /api/status.",
        "The user selects or drags an image into the upload zone.",
        "JavaScript previews the image and sends it to /api/predict.",
        "The page renders the prediction label, confidence badge, and probability bars.",
    ]:
        story.append(bullet(item))
    story.append(PageBreak())

    story.extend(section("Deep Learning Model Architecture"))
    story.append(
        p(
            "The classifier uses transfer learning with ResNet50. The convolutional base is pretrained on ImageNet and "
            "kept frozen, while a custom dense classification head is trained for the two target classes."
        )
    )
    story.append(
        flow_diagram(
            ["224x224 RGB", "ResNet50 Base", "Global Avg Pool", "Dense + Dropout", "Softmax"],
            [BLUE, TEAL, GREEN, AMBER, RED],
        )
    )
    story.append(p("Figure 4 - Model architecture from input image to two-class output.", "caption"))
    story.append(
        table(
            [
                ["Layer / Stage", "Configuration"],
                ["Input", "224 x 224 x 3 RGB image"],
                ["Preprocessing", "tensorflow.keras.applications.resnet50.preprocess_input"],
                ["Backbone", "ResNet50, ImageNet weights, include_top=False"],
                ["Pooling", "GlobalAveragePooling2D"],
                ["Dense block 1", "Dense(512, relu) + Dropout(0.5)"],
                ["Dense block 2", "Dense(256, relu) + Dropout(0.3)"],
                ["Output", "Dense(2, softmax) for Fake and Real"],
                ["Loss", "Categorical cross-entropy"],
                ["Optimizer", "Adam with learning rate 0.0001"],
            ],
            widths=[1.75 * inch, 4.85 * inch],
        )
    )
    story.append(p("Why Transfer Learning?", "h2"))
    story.append(
        p(
            "Training a deep CNN from scratch requires very large datasets and long GPU training time. ResNet50 already "
            "contains strong image features learned from ImageNet, so the project can adapt those features to the "
            "deepfake detection task with a smaller training effort."
        )
    )
    story.append(PageBreak())

    story.extend(section("Training Pipeline"))
    story.append(
        p(
            "Training is implemented in backend/model/trainer.py. The pipeline can use a local dataset, a cached KaggleHub "
            "dataset, or download the configured Kaggle dataset automatically."
        )
    )
    story.append(
        flow_diagram(
            ["Resolve Data", "Augment Train", "Build Model", "Fit Model", "Save Best"],
            [BLUE, TEAL, GREEN, AMBER, RED],
        )
    )
    story.append(p("Figure 5 - Training workflow with augmentation and checkpointing.", "caption"))
    story.append(
        table(
            [
                ["Training Element", "Implementation"],
                ["Dataset source", "Local datasets/Dataset or KaggleHub dataset manjilkarki/deepfake-and-real-images"],
                ["Train augmentation", "Rotation, shift, shear, zoom, horizontal flip, nearest fill"],
                ["Validation data", "Preprocessing only; no augmentation"],
                ["Callbacks", "EarlyStopping, ModelCheckpoint, ReduceLROnPlateau"],
                ["Default epochs", "20"],
                ["Batch size", "32"],
                ["Saved model", "deepfake_model.h5"],
            ],
            widths=[1.75 * inch, 4.85 * inch],
        )
    )
    story.append(p("Dataset Layout", "h2"))
    story.append(
        Preformatted(
            """datasets/Dataset/
|-- Train/Fake and Train/Real
|-- Validation/Fake and Validation/Real
|-- Test/Fake and Test/Real""",
            S["code"],
        )
    )
    story.append(PageBreak())

    story.extend(section("Evaluation and Results"))
    story.append(
        p(
            "The evaluation script computes more than accuracy. It reports macro F1, per-class precision, per-class recall, "
            "per-class F1, and a confusion matrix so that both Fake and Real performance can be inspected."
        )
    )
    story.append(
        table(
            [
                ["Metric", "Result"],
                ["Accuracy", "83.50%"],
                ["Macro F1-score", "83.41%"],
                ["Fake F1-score", "84.65%"],
                ["Real F1-score", "82.16%"],
                ["Evaluation sample", "200 balanced test images"],
            ],
            widths=[2.25 * inch, 4.35 * inch],
        )
    )
    story.append(p("Evaluation Logic", "h2"))
    story.append(
        flow_diagram(
            ["Load Model", "Load Test Images", "Preprocess", "Predict", "Metrics"],
            [BLUE, TEAL, GREEN, AMBER, RED],
        )
    )
    story.append(p("Figure 6 - Evaluation workflow from saved model to final metrics.", "caption"))
    story.append(p("Interpretation", "h2"))
    story.append(
        p(
            "The accuracy is strong enough for academic demonstration and prototype use. However, deepfake detection is a "
            "high-risk domain, so the report treats the model as a decision-support system rather than final forensic proof."
        )
    )
    story.append(PageBreak())

    story.extend(section("Security, Reliability, and Design Decisions"))
    story.append(p("Security Measures", "h2"))
    story.append(
        table(
            [
                ["Measure", "Where Used", "Purpose"],
                ["Allowed extensions", "Flask API", "Reject unsupported file types."],
                ["secure_filename", "Upload route", "Prevent unsafe uploaded filenames."],
                ["16 MB max upload", "Flask config", "Avoid very large uploads."],
                ["Temporary cleanup", "Prediction route", "Delete uploaded files after processing."],
                ["Cached model loading", "Streamlit", "Improve speed and reduce repeated model loading."],
                ["Confidence threshold", "Streamlit UI", "Show Uncertain when confidence is below 60%."],
            ],
            widths=[1.6 * inch, 1.45 * inch, 3.55 * inch],
        )
    )
    story.append(p("Important Design Decisions", "h2"))
    for item in [
        "Prediction uses the full image, not the face crop, because the model was trained on full resized images.",
        "The face crop is still shown to the user as a helpful preview.",
        "The ResNet50 backbone is frozen to reduce overfitting and training cost.",
        "The Flask API and Streamlit UI both use the same final model file for consistent predictions.",
    ]:
        story.append(bullet(item))
    story.append(PageBreak())

    story.extend(section("Real-Time User Experience"))
    story.append(
        p(
            "The user experience is intentionally simple: provide a clear face image, click Predict or Analyze, and receive a "
            "visual decision with confidence. The Streamlit app is best for live demonstration, while the Flask frontend shows "
            "how the model can be embedded in a normal web application."
        )
    )
    story.append(
        table(
            [
                ["Interface", "What the User Does", "Output"],
                ["Streamlit Upload", "Uploads a face image.", "Preview, detected face, prediction card."],
                ["Streamlit Camera", "Captures a live image.", "Real/Fake/Uncertain with probabilities."],
                ["HTML Frontend", "Drops image in upload zone.", "Result icon, confidence, probability bars."],
                ["REST Client", "Sends multipart request.", "JSON prediction response."],
            ],
            widths=[1.45 * inch, 2.45 * inch, 2.7 * inch],
        )
    )
    story.append(p("Advantages", "h2"))
    story.append(
        table(
            [
                ["Advantage", "Meaning in Practice"],
                ["End-to-end", "Includes model, backend, frontend, training, evaluation, and report."],
                ["Modular", "UI, API, and model code are separated."],
                ["Explainable output", "Shows confidence and both class probabilities."],
                ["Demo-ready", "Streamlit supports quick upload and webcam testing."],
                ["Integration-ready", "Flask exposes a reusable prediction API."],
                ["Extensible", "Can add video support, Grad-CAM, or stronger model backbones later."],
            ],
            widths=[1.75 * inch, 4.85 * inch],
        )
    )
    story.append(PageBreak())

    story.extend(section("Setup and Deployment"))
    story.append(p("Local Setup", "h2"))
    story.append(
        Preformatted(
            """cd "C:\\Users\\Sharan Mailurkar\\Desktop\\deepfack detection"
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
python setup.py""",
            S["code"],
        )
    )
    story.append(p("Run Streamlit App", "h2"))
    story.append(Preformatted("venv\\Scripts\\streamlit.exe run app.py\n# Open http://localhost:8501", S["code"]))
    story.append(p("Run Flask Backend and HTML Frontend", "h2"))
    story.append(Preformatted("venv\\Scripts\\python.exe backend/app.py\n# Open http://localhost:5000", S["code"]))
    story.append(p("Train and Evaluate", "h2"))
    story.append(
        Preformatted(
            """venv\\Scripts\\python.exe backend/model/trainer.py
venv\\Scripts\\python.exe backend/model/evaluate_model.py --samples-per-class 100""",
            S["code"],
        )
    )
    story.append(p("Technology Stack", "h2"))
    story.append(
        table(
            [
                ["Area", "Technologies"],
                ["Deep Learning", "TensorFlow, Keras, ResNet50"],
                ["Computer Vision", "OpenCV, Pillow"],
                ["Interactive UI", "Streamlit"],
                ["Backend API", "Flask, Flask-CORS, Werkzeug"],
                ["Frontend", "HTML5, CSS3, Vanilla JavaScript"],
                ["Data / Utilities", "NumPy, SciPy, Pandas, KaggleHub, tqdm"],
                ["Report", "ReportLab PDF generation"],
            ],
            widths=[1.7 * inch, 4.9 * inch],
        )
    )
    story.append(PageBreak())

    story.extend(section("Applications, Limitations, and Future Scope"))
    story.append(p("Applications", "h2"))
    for item in [
        "Academic demonstration of deep learning and computer vision.",
        "Prototype for image authenticity checking.",
        "REST API example for integrating AI models into web applications.",
        "Foundation for media forensics experiments.",
        "Learning project for full-stack AI deployment.",
    ]:
        story.append(bullet(item))
    story.append(p("Current Limitations", "h2"))
    for item in [
        "The model classifies still images only; video deepfake detection is not implemented.",
        "Accuracy is suitable for demonstration, not high-stakes forensic judgment.",
        "Generalization may reduce on newer deepfake generation methods.",
        "Haarcascade face detection can fail on side faces, occlusions, and low-light images.",
    ]:
        story.append(bullet(item))
    story.append(p("Future Scope", "h2"))
    for item in [
        "Add video upload and frame-by-frame deepfake analysis.",
        "Use stronger backbones such as EfficientNet, Xception, or Vision Transformers.",
        "Add Grad-CAM heatmaps to explain which image regions influenced the result.",
        "Improve dataset diversity with FaceForensics++, DFDC, and compressed images.",
        "Add Docker deployment, authentication, rate limiting, and model versioning.",
    ]:
        story.append(bullet(item))
    story.append(PageBreak())

    story.extend(section("Conclusion"))
    story.append(
        p(
            "The Deepfake Detection System successfully demonstrates a complete full-stack AI workflow. It begins with a "
            "structured dataset, trains a ResNet50 transfer-learning classifier, evaluates the model with meaningful metrics, "
            "and deploys the result through both Streamlit and Flask-based interfaces."
        )
    )
    story.append(
        p(
            "The strongest part of the project is its completeness. It does not stop at prediction code; it includes user "
            "interfaces, API endpoints, training scripts, evaluation scripts, documentation, and a final PDF report. This makes "
            "it a strong academic project and a useful base for future deepfake forensics work."
        )
    )
    story.append(p("In one sentence", "h2"))
    story.append(
        p(
            "This project turns a trained deepfake classifier into a complete, usable AI application for image authenticity verification."
        )
    )
    story.append(Spacer(1, 0.15 * inch))
    story.append(
        table(
            [
                ["Final Deliverable", "Status"],
                ["Trained model", "Complete"],
                ["Streamlit app", "Complete"],
                ["Flask API", "Complete"],
                ["HTML frontend", "Complete"],
                ["Evaluation report", "Complete"],
                ["PDF project report", "Complete"],
            ],
            widths=[2.4 * inch, 2.2 * inch],
        )
    )
    return story


def main():
    global S
    register_fonts()
    S = styles()
    doc = ProjectDoc(str(OUTPUT_PDF))
    doc.build(build_story())
    print(f"Created {OUTPUT_PDF}")


if __name__ == "__main__":
    main()
