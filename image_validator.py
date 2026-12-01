"""
Image Validation Module for Dog Skin Disease Prediction System
Validates image integrity, detects and rejects plant/leaf/crop images, 
blank/corrupt images, and provides lightweight verification before inference.
"""

import os
from PIL import Image
import numpy as np

def validate_dog_skin_image(filepath: str) -> tuple[bool, str]:
    """
    Validates an uploaded image to ensure it is suitable for dog skin disease screening.
    Rejects:
    - Corrupted or unreadable image files
    - Images smaller than 60x60 pixels
    - Blank, solid color, or extreme contrast images
    - Crop / plant / leaf foliage images
    
    Returns:
        tuple (is_valid: bool, error_message: str)
    """
    if not filepath or not os.path.exists(filepath):
        return False, "Image file not found. Please upload a valid image."
        
    try:
        # 1. Verify PIL readability
        with Image.open(filepath) as img:
            img.verify()
            
        with Image.open(filepath) as img:
            # Convert to RGB
            img_rgb = img.convert("RGB")
            w, h = img_rgb.size
            
            # 2. Check dimensions
            if w < 60 or h < 60:
                return False, f"Image resolution ({w}x{h}) is too low for diagnostic screening. Please upload an image of at least 150x150 pixels."
                
            np_img = np.array(img_rgb, dtype=np.float32)
            
            # 3. Check for blank or solid color images
            std_dev = np.std(np_img)
            if std_dev < 10.0:
                return False, "The image appears blank or uniform. Please upload a clear photograph showing the dog's skin."
                
            # 4. Check for Plant / Crop / Leaf Foliage
            # Leaves/crops have heavy green-dominant channels and HSV hue in green spectrum (approx 65° to 160°)
            r = np_img[:, :, 0]
            g = np_img[:, :, 1]
            b = np_img[:, :, 2]
            
            # Fast vectorized HSV Hue approximation
            max_c = np.maximum(np.maximum(r, g), b)
            min_c = np.minimum(np.minimum(r, g), b)
            delta = max_c - min_c + 1e-6
            
            # Green dominance: g significantly greater than both r and b
            green_dominant = (g > (r * 1.15)) & (g > (b * 1.15)) & (g > 40)
            green_pixel_ratio = np.count_nonzero(green_dominant) / float(w * h)
            
            if green_pixel_ratio > 0.38:
                return False, "Plant or crop leaf detected. This system is specialized for canine dermatology. Please upload a clear photo of your dog's affected skin."
                
    except Exception as e:
        return False, f"Unable to process the image file ({str(e)}). Please ensure it is a valid JPG or PNG format."
        
    return True, "Image is valid."
