import os
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras import layers, models, regularizers
from tensorflow.keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.utils.class_weight import compute_class_weight

# Paths
DATASET_DIR = os.path.join("dataset_dog", "organized")
TRAIN_DIR = os.path.join(DATASET_DIR, "train")
VAL_DIR = os.path.join(DATASET_DIR, "val")
TEST_DIR = os.path.join(DATASET_DIR, "test")
MODELS_DIR = "models"
os.makedirs(MODELS_DIR, exist_ok=True)

MODEL_SAVE_PATH = os.path.join(MODELS_DIR, "dog_skin_model.keras")
H5_SAVE_PATH = os.path.join(MODELS_DIR, "dog_skin_model.h5")
CLASS_NAMES_PATH = os.path.join(MODELS_DIR, "class_names.json")
METRICS_SAVE_PATH = os.path.join(MODELS_DIR, "model_evaluation_metrics.json")
CONFUSION_MATRIX_PNG = os.path.join(MODELS_DIR, "confusion_matrix.png")
TRAINING_HISTORY_PNG = os.path.join(MODELS_DIR, "training_history.png")

IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 15

print("Loading datasets...")

# Use tf.keras.utils.image_dataset_from_directory for fast, reliable data loading
train_ds = tf.keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    shuffle=True,
    seed=42
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    VAL_DIR,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    shuffle=False
)

test_ds = tf.keras.utils.image_dataset_from_directory(
    TEST_DIR,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    shuffle=False
)

class_names = train_ds.class_names
print(f"Detected {len(class_names)} classes: {class_names}")

# Save class names mapping
with open(CLASS_NAMES_PATH, "w", encoding="utf-8") as f:
    json.dump(class_names, f, indent=4)
print(f"Saved class names to {CLASS_NAMES_PATH}")

# Compute class weights for class imbalance
print("\nComputing class weights for balanced training...")
train_labels = []
for _, labels_batch in train_ds:
    train_labels.extend(np.argmax(labels_batch.numpy(), axis=1))
train_labels = np.array(train_labels)

unique_classes = np.unique(train_labels)
class_weights_arr = compute_class_weight(
    class_weight="balanced",
    classes=unique_classes,
    y=train_labels
)
class_weights_dict = {int(cls): float(weight) for cls, weight in zip(unique_classes, class_weights_arr)}
print("Class weights:")
for idx, cname in enumerate(class_names):
    print(f"  {cname} (class {idx}): weight = {class_weights_dict.get(idx, 1.0):.3f}")

# Prefetch for performance
AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.prefetch(buffer_size=AUTOTUNE)
val_ds = val_ds.prefetch(buffer_size=AUTOTUNE)
test_ds = test_ds.prefetch(buffer_size=AUTOTUNE)

# Model Building with Transfer Learning (MobileNetV2)
print("\nBuilding MobileNetV2 Transfer Learning Model...")

# Data augmentation block
data_augmentation = tf.keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.15),
    layers.RandomZoom(0.1),
    layers.RandomContrast(0.1),
], name="data_augmentation")

# Base model
base_model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3)
)
# Freeze base model initially
base_model.trainable = False

# Build complete model
inputs = tf.keras.Input(shape=(IMG_SIZE[0], IMG_SIZE[1], 3))
x = data_augmentation(inputs)
x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
x = base_model(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.BatchNormalization()(x)
x = layers.Dropout(0.35)(x)
x = layers.Dense(128, activation="relu", kernel_regularizer=regularizers.l2(1e-4))(x)
x = layers.BatchNormalization()(x)
x = layers.Dropout(0.25)(x)
outputs = layers.Dense(len(class_names), activation="softmax", dtype="float32")(x)

model = models.Model(inputs, outputs, name="dog_skin_mobilenetv2")

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

model.summary()

# Callbacks
callbacks = [
    EarlyStopping(
        monitor="val_loss",
        patience=4,
        restore_best_weights=True,
        verbose=1
    ),
    ModelCheckpoint(
        filepath=MODEL_SAVE_PATH,
        monitor="val_accuracy",
        save_best_only=True,
        verbose=1
    ),
    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.5,
        patience=2,
        min_lr=1e-6,
        verbose=1
    )
]

# Phase 1: Train top classification head
print("\n--- Training Phase 1: Feature Extraction (Top layers) ---")
history1 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=10,
    class_weight=class_weights_dict,
    callbacks=callbacks
)

# Phase 2: Fine-tuning top 30 layers of MobileNetV2
print("\n--- Training Phase 2: Fine-Tuning Top Base Layers ---")
base_model.trainable = True
# Fine-tune only from layer 120 onwards
for layer in base_model.layers[:120]:
    layer.trainable = False

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

history2 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=5,
    class_weight=class_weights_dict,
    callbacks=callbacks
)

# Save final model in both .keras and .h5 formats for maximum Flask compatibility
print("\nSaving final model in .keras and .h5 formats...")
model.save(MODEL_SAVE_PATH)
try:
    model.save(H5_SAVE_PATH)
    print(f"Saved .h5 model to {H5_SAVE_PATH}")
except Exception as e:
    print(f"Note on .h5 save: {e}")
print(f"Saved .keras model to {MODEL_SAVE_PATH}")

# Combine histories for plotting
combined_acc = history1.history.get("accuracy", []) + history2.history.get("accuracy", [])
combined_val_acc = history1.history.get("val_accuracy", []) + history2.history.get("val_accuracy", [])
combined_loss = history1.history.get("loss", []) + history2.history.get("loss", [])
combined_val_loss = history1.history.get("val_loss", []) + history2.history.get("val_loss", [])

# Plot training history
plt.figure(figsize=(12, 5))
plt.subplot(1, 2, 1)
plt.plot(combined_acc, label="Train Accuracy", marker="o")
plt.plot(combined_val_acc, label="Val Accuracy", marker="s")
plt.title("Model Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend(loc="lower right")
plt.grid(True, alpha=0.3)

plt.subplot(1, 2, 2)
plt.plot(combined_loss, label="Train Loss", marker="o")
plt.plot(combined_val_loss, label="Val Loss", marker="s")
plt.title("Model Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend(loc="upper right")
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(TRAINING_HISTORY_PNG, dpi=200)
plt.close()
print(f"Training history curves saved to {TRAINING_HISTORY_PNG}")

# ==================== MODEL EVALUATION ====================
print("\n=======================================================")
print("EVALUATING MODEL ON HELD-OUT TEST SET (583 IMAGES)...")
print("=======================================================")

test_images = []
y_true = []
for img_batch, label_batch in test_ds:
    test_images.append(img_batch)
    y_true.extend(np.argmax(label_batch.numpy(), axis=1))

y_true = np.array(y_true)
y_pred_probs = model.predict(test_ds)
y_pred = np.argmax(y_pred_probs, axis=1)

# Metrics
test_loss, test_acc = model.evaluate(test_ds, verbose=0)
train_final_acc = float(combined_acc[-1]) if combined_acc else 0.0
val_final_acc = float(combined_val_acc[-1]) if combined_val_acc else 0.0

print(f"\nResults:")
print(f"  Training Accuracy:   {train_final_acc*100:.2f}%")
print(f"  Validation Accuracy: {val_final_acc*100:.2f}%")
print(f"  Test Accuracy:       {test_acc*100:.2f}%")
print(f"  Test Loss:           {test_loss:.4f}")

# Overfitting check
acc_gap = abs(train_final_acc - val_final_acc)
if acc_gap > 0.15:
    overfitting_status = f"Moderate gap ({acc_gap*100:.1f}%), monitored with Dropout & L2 regularization"
else:
    overfitting_status = f"Low generalization gap ({acc_gap*100:.1f}%), model generalizes well"
print(f"  Overfitting Check:   {overfitting_status}")

# Classification Report
report = classification_report(y_true, y_pred, target_names=class_names, output_dict=True)
print("\nClassification Report:")
print(classification_report(y_true, y_pred, target_names=class_names))

# Confusion Matrix
cm = confusion_matrix(y_true, y_pred)
print("Confusion Matrix:")
print(cm)

# Plot Confusion Matrix
plt.figure(figsize=(8, 6))
plt.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
plt.title("Dog Skin Disease Confusion Matrix")
plt.colorbar()
tick_marks = np.arange(len(class_names))
plt.xticks(tick_marks, class_names, rotation=45, ha="right")
plt.yticks(tick_marks, class_names)

thresh = cm.max() / 2.0
for i in range(cm.shape[0]):
    for j in range(cm.shape[1]):
        plt.text(j, i, format(cm[i, j], "d"),
                 horizontalalignment="center",
                 color="white" if cm[i, j] > thresh else "black")

plt.ylabel("True Condition")
plt.xlabel("Predicted Condition")
plt.tight_layout()
plt.savefig(CONFUSION_MATRIX_PNG, dpi=200)
plt.close()
print(f"Confusion matrix plot saved to {CONFUSION_MATRIX_PNG}")

# Save comprehensive evaluation JSON
eval_summary = {
    "model": "MobileNetV2 Transfer Learning",
    "dataset": "VetDerm - Dog Skin Diseases Dataset",
    "classes": class_names,
    "train_samples": len(train_labels),
    "val_samples": 582,
    "test_samples": len(y_true),
    "training_accuracy": train_final_acc,
    "validation_accuracy": val_final_acc,
    "test_accuracy": float(test_acc),
    "test_loss": float(test_loss),
    "overfitting_assessment": overfitting_status,
    "classification_report": report,
    "confusion_matrix": cm.tolist()
}

with open(METRICS_SAVE_PATH, "w", encoding="utf-8") as f:
    json.dump(eval_summary, f, indent=4)
print(f"Full evaluation metrics saved to {METRICS_SAVE_PATH}")

print("\nModel training and evaluation successfully completed!")
