import os
import json
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from disease_info import get_disease_info

# Model and classes path
model_path = os.path.join("models", "dog_skin_model.keras")
if not os.path.exists(model_path):
    model_path = os.path.join("models", "dog_skin_model.h5")

class_names_path = os.path.join("models", "class_names.json")
if os.path.exists(class_names_path):
    with open(class_names_path, "r", encoding="utf-8") as f:
        classes = json.load(f)
else:
    classes = ["Demodicosis", "Dermatitis", "Fungal_infections", "Healthy", "Hypersensitivity", "Ringworm"]

img_size = 224
_cached_model = None

def get_model():
    global _cached_model
    if _cached_model is None:
        print(f"Loading model from {model_path}...")
        _cached_model = load_model(model_path)
    return _cached_model

def predict_dog_skin(img_path: str):
    """Predicts canine skin condition from an image."""
    if not os.path.exists(img_path):
        print(f"Error: File {img_path} not found.")
        return None
        
    model = get_model()
    
    img = image.load_img(img_path, target_size=(img_size, img_size))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    
    preds = model.predict(img_array, verbose=0)
    pred_idx = int(np.argmax(preds[0]))
    confidence = float(preds[0][pred_idx]) * 100.0
    condition = classes[pred_idx]
    
    info = get_disease_info(condition)
    
    print("\n--- Canine Dermatology Prediction ---")
    print(f"Image:               {os.path.basename(img_path)}")
    print(f"Predicted Condition: {condition} ({info['display_name']})")
    print(f"Confidence:          {confidence:.2f}%")
    if confidence < 70.0:
        print("Status:              LOW CONFIDENCE (< 70%). Please consult a veterinarian or upload a clearer photo.")
    else:
        print(f"Status:              Screening Complete. Severity: {info['severity']}")
    print(f"Veterinary Advisory: {info['vet_recommendation']}")
    
    return {
        "condition": condition,
        "confidence": confidence,
        "info": info
    }

if __name__ == "__main__":
    import sys
    test_file = sys.argv[1] if len(sys.argv) > 1 else "test.JPG"
    predict_dog_skin(test_file)
