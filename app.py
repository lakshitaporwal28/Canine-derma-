import os
import json
print("RUNNING FROM:", os.getcwd())
from dotenv import load_dotenv

# Ensure .env is loaded from the project root directory
env_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(dotenv_path=env_file_path, override=True)

import certifi
from flask import Flask, render_template, request, session, redirect, url_for, flash, jsonify
from functools import wraps
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from pymongo import MongoClient
from datetime import datetime

# Canine Dermatology imports
from disease_info import get_disease_info, DOG_DISEASE_INFO
from image_validator import validate_dog_skin_image
from ai_advisor import get_ai_chat_response

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "caninederm_secret_key_123")  # Required for sessions

# MongoDB Atlas Connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://rishiporwal2004_db_user:Lakshita2004@crop-history.vp7zog6.mongodb.net/?retryWrites=true&w=majority&appName=crop-history")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "crop_db_test")

client = None
db = None
users_collection = None
history_collection = None

try:
    print("======================================================")
    print("Attempting to connect to MongoDB Atlas...")
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2500, connectTimeoutMS=2500, socketTimeoutMS=2500, tlsCAFile=certifi.where())
    client.server_info()  # Trigger immediate connection check
    db = client[MONGO_DB_NAME]
    users_collection = db["users"]
    history_collection = db["history"]
    print("[DATABASE SUCCESS] Successfully connected to MongoDB Atlas!")
    print(f"Active Database: {db.name}")
    print(f"Collections configured: 'users' -> {db.name}.users, 'history' -> {db.name}.history")
    print("======================================================")
except Exception as e:
    print("======================================================")
    print("[DATABASE ERROR] Failed to connect to MongoDB Atlas!")
    print(f"Error details: {e}")
    print("WARNING: User authentication and scan history REQUIRE MongoDB Atlas.")
    print("Local SQLite fallback has been removed per system specification.")
    print("======================================================")
    users_collection = None
    history_collection = None

# Class names for Dog Skin Disease Model
CLASS_NAMES_PATH = os.path.join("models", "class_names.json")
if os.path.exists(CLASS_NAMES_PATH):
    with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
        dog_classes = json.load(f)
else:
    dog_classes = [
        "Demodicosis",
        "Dermatitis",
        "Fungal_infections",
        "Healthy",
        "Hypersensitivity",
        "Ringworm"
    ]
print("Configured Dog Skin Disease classes:", dog_classes)

# Load Dog Skin Disease Model
img_size = 224
dog_model = None

def get_model():
    """Lazy load or retrieve the trained dog skin model."""
    global dog_model
    if dog_model is None:
        model_keras = os.path.join("models", "dog_skin_model.keras")
        model_h5 = os.path.join("models", "dog_skin_model.h5")
        
        target_path = None
        if os.path.exists(model_keras):
            target_path = model_keras
        elif os.path.exists(model_h5):
            target_path = model_h5
            
        if target_path:
            try:
                print(f"Loading dog skin model from {target_path}...")
                dog_model = load_model(target_path)
                print(f"[MODEL SUCCESS] Successfully loaded dog skin model from {target_path}!")
            except Exception as e:
                print(f"[MODEL ERROR] Error loading model from {target_path}: {e}")
                dog_model = None
        else:
            print("[MODEL WARNING] Dog skin model file not yet available on disk.")
    return dog_model

# Try preloading model at startup
get_model()

# Authentication Decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "phone" not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    user_name = session.get("name", "Pet Parent")

    if request.method == "POST":
        if "file" not in request.files:
            flash("No file part provided. Please upload a dog skin image.")
            return redirect(url_for('index'))

        file = request.files["file"]
        if file.filename == "":
            flash("No file selected. Please select a clear dog skin photograph.")
            return redirect(url_for('index'))

        # Save uploaded image
        upload_folder = os.path.join("static", "uploads")
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)

        filepath = os.path.join(upload_folder, file.filename)
        file.save(filepath)

        # 1. Image Validation Check
        is_valid, validation_msg = validate_dog_skin_image(filepath)
        if not is_valid:
            flash(validation_msg)
            return redirect(url_for('index'))

        # 2. Model Availability Check
        model = get_model()
        if model is None:
            flash("Dog disease classification model is currently loading. Please retry in a few moments.")
            return redirect(url_for('index'))

        # 3. Preprocess Image
        try:
            img = image.load_img(filepath, target_size=(img_size, img_size))
            img_array = image.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            # Model contains built-in preprocessing and data augmentation layer
        except Exception as e:
            flash(f"Error preprocessing image: {e}")
            return redirect(url_for('index'))

        # 4. Model Prediction
        try:
            preds = model.predict(img_array)
            predicted_idx = int(np.argmax(preds[0]))
            confidence_val = float(preds[0][predicted_idx]) * 100.0
            confidence_str = f"{confidence_val:.1f}%"
            prediction = dog_classes[predicted_idx]
        except Exception as e:
            print(f"[ERROR] Prediction failed: {e}")
            flash("Inference failed on the uploaded specimen. Please try another image.")
            return redirect(url_for('index'))

        # 5. Confidence Threshold Check (70% rule)
        is_low_confidence = (confidence_val < 70.0)

        # Prepare status and metadata
        if prediction.lower() == "healthy":
            disease_status = "Healthy"
            severity = "None"
        else:
            disease_status = "Condition Detected"
            if is_low_confidence:
                severity = "Uncertain"
            else:
                severity = "Moderate to High"

        # Look up disease information mapping
        disease_info = get_disease_info(prediction)

        # 6. Save Scan to MongoDB Atlas
        if history_collection is not None:
            try:
                history_collection.insert_one({
                    "user_phone": session.get("phone"),
                    "user_name": user_name,
                    "condition": prediction,
                    "disease": prediction,  # Keep for compatibility
                    "confidence": confidence_str,
                    "confidence_val": confidence_val,
                    "is_low_confidence": is_low_confidence,
                    "severity": disease_info.get("severity", severity),
                    "disease_status": disease_status,
                    "filename": file.filename,
                    "date": datetime.now()
                })
            except Exception as e:
                print("[ERROR] Failed to save history to MongoDB Atlas:", e)

        return render_template(
            "result.html",
            prediction=prediction,
            disease_info=disease_info,
            filename=file.filename,
            confidence=confidence_str,
            confidence_val=confidence_val,
            is_low_confidence=is_low_confidence,
            severity=disease_info.get("severity", severity),
            disease_status=disease_status,
            user_name=user_name
        )

    return render_template("index.html", user_name=user_name)


@app.route("/api/chat", methods=["POST"])
def api_chat():
    """
    AI Veterinary Chatbot Endpoint
    Accepts user questions about the screening report and explains clinical
    descriptions, symptoms, precautions, and veterinary guidance in plain, simple language.
    """
    try:
        data = request.get_json(force=True, silent=True) or {}
        user_message = data.get("message", "").strip()
        condition = data.get("condition", "General").strip()
        disease_info = data.get("disease_info", None)

        if not user_message:
            return jsonify({
                "success": False,
                "error": "Please enter a question or select an explanation option."
            }), 400

        bot_reply = get_ai_chat_response(
            user_message=user_message,
            condition=condition,
            disease_info=disease_info
        )

        return jsonify({
            "success": True,
            "reply": bot_reply,
            "condition": condition
        })
    except Exception as e:
        print(f"[API ERROR] Chatbot endpoint exception: {e}")
        return jsonify({
            "success": False,
            "error": "Failed to generate AI explanation. Please try again."
        }), 500


@app.route("/ask-ai")
def ask_ai():
    """
    Dedicated Ask AI Veterinary Assistant Page
    Enables users to ask questions about any canine skin condition, symptoms,
    precautions, or veterinary guidance in plain language.
    """
    condition = request.args.get("condition", "Ringworm").strip()
    disease_info = get_disease_info(condition)
    return render_template(
        "ask_ai.html",
        condition=condition,
        disease_info=disease_info,
        user_name=session.get("name", "Pet Parent")
    )


@app.route("/history")
@login_required
def history():
    user_phone = session.get("phone")
    history_records = []
    mongo_error = None
    if history_collection is not None:
        try:
            history_records = list(history_collection.find({"user_phone": user_phone}).sort("date", -1))
        except Exception as e:
            print("[ERROR] Error fetching history from MongoDB Atlas:", e)
            mongo_error = str(e)
            history_records = []
    else:
        mongo_error = "MongoDB Atlas is not connected."

    return render_template(
        "history.html",
        history=history_records,
        mongo_error=mongo_error,
        user_name=session.get("name")
    )


@app.route("/about")
@login_required
def about():
    return render_template("about.html", user_name=session.get("name"))


@app.route("/profile")
@login_required
def profile():
    user_phone = session.get("phone")
    user = None
    total_scans = 0
    healthy_scans = 0
    
    if users_collection is not None:
        try:
            user = users_collection.find_one({"phone": user_phone})
        except Exception as e:
            print("[ERROR] Error fetching user profile from MongoDB Atlas:", e)
            
    if history_collection is not None:
        try:
            total_scans = history_collection.count_documents({"user_phone": user_phone})
            healthy_scans = history_collection.count_documents({
                "user_phone": user_phone, 
                "disease_status": "Healthy"
            })
        except Exception as e:
            print("[ERROR] Error querying history stats from MongoDB Atlas:", e)
            
    return render_template(
        "profile.html", 
        user=user, 
        total_scans=total_scans, 
        healthy_scans=healthy_scans,
        user_name=session.get("name")
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        if users_collection is None:
            flash("Database connection error: Unable to connect to MongoDB Atlas. Please try again later.")
            return redirect(url_for("register"))
            
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()
        
        if not phone or not password or not name:
            flash("All fields (name, phone, password) are required.")
            return redirect(url_for("register"))
            
        try:
            existing_user = users_collection.find_one({"phone": phone})
            if existing_user:
                flash("Phone number already registered. Please log in.")
                return redirect(url_for("login"))
                
            users_collection.insert_one({
                "name": name,
                "phone": phone,
                "password": password,
                "created_at": datetime.now()
            })
            flash("Registration successful. Please log in.")
            return redirect(url_for("login"))
        except Exception as e:
            print("[ERROR] MongoDB Atlas user registration failed:", e)
            flash("Database error during registration. Please try again.")
            return redirect(url_for("register"))
        
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if users_collection is None:
            flash("Database connection error: Unable to connect to MongoDB Atlas. Please try again later.")
            return redirect(url_for("login"))
            
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()
        
        if not phone or not password:
            flash("Please enter both phone number and password.")
            return redirect(url_for("login"))
            
        try:
            user = users_collection.find_one({"phone": phone, "password": password})
            if user:
                session["phone"] = user["phone"]
                session["name"] = user.get("name", "Pet Parent")
                return redirect(url_for("index"))
            else:
                flash("Invalid phone number or password")
                return redirect(url_for("login"))
        except Exception as e:
            print("[ERROR] MongoDB Atlas login query failed:", e)
            flash("Database error during login. Please try again.")
            return redirect(url_for("login"))
            
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)