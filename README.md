# CanineDerm AI - Dog Skin Disease Prediction & Veterinary Advisory System

An AI-powered veterinary healthcare web application that detects and classifies canine dermatological conditions from uploaded skin images using Deep Transfer Learning (MobileNetV2), provides clinical symptom breakdowns, precautions, and veterinary consultation recommendations, and persists user screening history in MongoDB Atlas.

---

## 🐾 Project Overview

CanineDerm AI is an intelligent canine dermatology diagnostic assistant trained on the **VetDerm Dog Skin Diseases Dataset** (3,882 clinical images across 6 dermatological classes). Pet owners, veterinarians, and animal caregivers can upload a clear image of a dog's affected skin to receive rapid AI screening, confidence scoring, clinical descriptions, symptoms, precautions, and veterinary advice.

---

## 🌟 Key Features

- **Veterinary Deep Learning Classification**: Transfer learning using MobileNetV2 pretrained on ImageNet and fine-tuned on the VetDerm canine dermatology dataset.
- **6 Supported Conditions**:
  - **Ringworm (Dermatophytosis)** (Zoonotic fungal infection)
  - **Demodicosis (Demodex Mange)** (Parasitic folliculitis)
  - **Canine Dermatitis** (Erythema, acute moist hotspots, allergic inflammation)
  - **Fungal / Yeast Infections** (Malassezia dermatitis, lichenification)
  - **Hypersensitivity / Allergy** (Urticaria, hives, acute allergic reaction)
  - **Healthy Skin** (Normal coat and intact epidermal barrier)
- **Intelligent Pre-Inference Image Validation**:
  - Rejects crop, leaf, and plant foliage images.
  - Rejects blank, uniform, or corrupted uploads.
  - Validates minimum dimensions and formats (JPG, PNG, TIFF).
- **Clinical Confidence Thresholding (70% Rule)**:
  - If prediction confidence $\ge 70\%$: Displays confirmed screening with pathology description, common symptoms, precautions, and veterinary guidance.
  - If prediction confidence $< 70\%$: Displays low-confidence advisory (*"Prediction confidence is low. Please upload a clearer image or consult a veterinarian"*) without asserting an uncertain diagnosis.
- **MongoDB Atlas Cloud Persistence**:
  - Secure user registration and authentication.
  - Complete canine screening history with timestamp, condition, confidence, severity, and specimen image.
  - User profile with personal screening analytics.
- **Veterinary Safety & Ethical Disclaimers**: Clear guidance emphasizing AI screening as an educational and preliminary triage tool rather than a substitute for in-person veterinary microscopy.

---

## 🛠️ Technology Stack

### Frontend
- HTML5 & Vanilla CSS3 (Responsive modern design, glassmorphism, micro-animations)
- Vanilla JavaScript
- Phosphor Icons

### Backend
- Python 3.10 / 3.12
- Flask 3.1
- MongoDB Atlas (Cloud NoSQL via PyMongo & dnspython)
- Certifi (SSL/TLS certificate verification)
- Python-Dotenv

### Machine Learning & Vision
- TensorFlow & Keras
- MobileNetV2 (Pretrained on ImageNet, fine-tuned top layers)
- Scikit-learn (Classification metrics, balanced class weights, stratified splits)
- Matplotlib (Evaluation curve generation, confusion matrix plotting)
- Pillow (PIL Image processing and validation)

---

## 📁 Project Structure

```
├── models/
│   ├── dog_skin_model.keras          # Final trained MobileNetV2 model (11.6 MB)
│   ├── dog_skin_model.h5             # HDF5 model format compatibility
│   ├── class_names.json              # 6 target class names mapping
│   ├── model_evaluation_metrics.json # Test accuracy, precision, recall, F1, CM
│   ├── confusion_matrix.png          # Visual confusion matrix plot
│   └── training_history.png          # Accuracy and loss training curves
├── dataset_dog/
│   ├── paligemma_dataset.jsonl       # VetDerm dataset manifest
│   ├── images/                       # 3,882 original VetDerm images
│   └── organized/                    # Stratified splits (70% train, 15% val, 15% test)
│       ├── train/
│       ├── val/
│       └── test/
├── static/
│   ├── css/style.css                 # Application styling
│   ├── js/script.js                  # Drag-and-drop file upload & UX
│   └── uploads/                      # Uploaded scan storage
├── templates/
│   ├── index.html                    # Home / Dog skin image upload
│   ├── result.html                   # Screening result & veterinary advisory
│   ├── history.html                  # Past canine screening records
│   ├── about.html                    # Technology, dataset & mission overview
│   ├── profile.html                  # User profile & scan statistics
│   ├── login.html                    # User login
│   └── register.html                 # User registration
├── app.py                            # Flask application routes & MongoDB integration
├── disease_info.py                   # Comprehensive medical knowledge base (6 classes)
├── image_validator.py                # Plant/corrupt image validation filter
├── predict.py                        # Standalone CLI prediction script
├── train_dog_model.py                # Complete transfer learning training pipeline
├── test_e2e_flow.py                  # Automated 12-step end-to-end test suite
├── requirements.txt                  # Python dependencies
└── .env                              # Environment variables (MongoDB URI, SECRET_KEY)
```

---

## 📊 Model Performance & Evaluation

Trained on **3,882 images** using stratified train/val/test splits:
- **Test Accuracy**: **78.56%** on 583 unseen test images
- **Weighted Precision**: **83%**
- **Weighted Recall**: **79%**
- **Weighted F1-Score**: **78%**
- **Deployment Size**: Lightweight **11.6 MB** (optimized for fast cloud inference)

| Condition | Precision | Recall | F1-Score | Support |
|---|---|---|---|---|
| **Demodicosis** | 0.82 | 0.95 | 0.88 | 115 |
| **Dermatitis** | 1.00 | 0.44 | 0.62 | 108 |
| **Fungal Infections** | 0.58 | 0.70 | 0.64 | 71 |
| **Healthy Skin** | 0.99 | 0.72 | 0.83 | 94 |
| **Hypersensitivity** | 0.54 | 0.91 | 0.68 | 44 |
| **Ringworm** | 0.83 | 0.95 | 0.88 | 151 |

---

## 🚀 Installation & Running

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment (`.env`)
Ensure your `.env` file contains your MongoDB Atlas connection string:
```env
MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/?retryWrites=true&w=majority
MONGO_DB_NAME=crop_db_test
PORT=5000
SECRET_KEY=caninederm_secret_key_123
```

### 3. Run the Flask Web Application
```bash
python app.py
```
Open your browser at:
```
http://127.0.0.1:5000
```

### 4. Run Model Training (Optional)
To retrain or fine-tune the model:
```bash
python train_dog_model.py
```

### 5. Run Automated Verification Tests
To run the complete 12-step end-to-end verification suite:
```bash
python test_e2e_flow.py
```

### 6. Run CLI Prediction on Any Image
```bash
python predict.py path/to/dog_image.jpg
```

---

## 👨‍⚕️ Veterinary Medical Disclaimer
CanineDerm AI is designed solely for preliminary screening and educational awareness. It is not an official veterinary diagnosis, prescription, or definitive treatment plan. Always consult a licensed veterinarian for clinical diagnosis, microscopic cytological exams, and prescription treatments.
