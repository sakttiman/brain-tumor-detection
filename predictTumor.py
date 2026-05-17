from tensorflow.keras.models import load_model
import cv2 as cv
import numpy as np
import imutils
import os

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# Load the model globally
print("Loading Brain Tumor Detection Model...")
try:
    model = load_model('brain_tumor_detector.h5')
    print("✓ Model loaded successfully")
    print(f"  Model input shape: {model.input_shape}")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    model = None

def preprocess_image(image, target_size=(150, 150)):
    """
    Enhanced preprocessing for brain MRI images
    """
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Step 1: Apply CLAHE for contrast enhancement
    clahe = cv.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced = clahe.apply(gray)
    
    # Step 2: Apply Gaussian blur to reduce noise
    blurred = cv.GaussianBlur(enhanced, (3, 3), 0)
    
    # Step 3: Histogram equalization for better contrast
    equalized = cv.equalizeHist(blurred)
    
    # Step 4: Apply sharpening to enhance edges
    kernel = np.array([[-1,-1,-1],
                       [-1, 9,-1],
                       [-1,-1,-1]])
    sharpened = cv.filter2D(equalized, -1, kernel)
    
    # Step 5: Resize to target size
    resized = cv.resize(sharpened, target_size)
    
    # Step 6: Normalize pixel values
    normalized = resized / 255.0
    
    # Step 7: Add channel dimension (for grayscale to RGB conversion if needed)
    if len(normalized.shape) == 2:
        normalized = np.stack([normalized, normalized, normalized], axis=-1)
    
    return normalized

def predictTumor(image, use_ensemble=True):
    """
    Predicts whether an MRI image contains a tumor
    Returns: probability (float) between 0 and 1
    
    Parameters:
    - image: Input MRI image (numpy array from cv2.imread)
    - use_ensemble: If True, uses multiple preprocessing methods for better accuracy
    """
    
    if model is None:
        print("✗ Model not loaded!")
        return 0.5  # Return neutral prediction
    
    # Get model input shape
    if len(model.input_shape) == 4:
        target_size = (model.input_shape[1], model.input_shape[2])
    else:
        target_size = (150, 150)  # Default size
    
    if use_ensemble:
        # Method 1: Standard preprocessing
        img1 = preprocess_image(image, target_size)
        
        # Method 2: Multi-scale preprocessing
        img2 = cv.resize(image, (300, 300))
        img2 = preprocess_image(img2, target_size)
        
        # Method 3: Flipped image (data augmentation)
        flipped = cv.flip(image, 1)
        img3 = preprocess_image(flipped, target_size)
        
        # Method 4: Slightly rotated image
        center = (image.shape[1]//2, image.shape[0]//2)
        rotation_matrix = cv.getRotationMatrix2D(center, 5, 1.0)
        rotated = cv.warpAffine(image, rotation_matrix, (image.shape[1], image.shape[0]))
        img4 = preprocess_image(rotated, target_size)
        
        # Get predictions from all methods
        predictions = []
        
        for img in [img1, img2, img3, img4]:
            input_data = np.expand_dims(img, axis=0)
            pred = model.predict(input_data, verbose=0)
            
            # Extract prediction value
            if isinstance(pred, (list, np.ndarray)):
                if len(pred.shape) == 2 and pred.shape[1] == 2:  # Binary classification
                    prob = float(pred[0][1])  # Tumor probability
                else:
                    prob = float(pred[0][0])  # Single output
            else:
                prob = float(pred)
            
            predictions.append(prob)
        
        # Calculate weighted average (give more weight to original)
        weights = [0.4, 0.3, 0.15, 0.15]
        prob = np.average(predictions, weights=weights)
        
    else:
        # Single method prediction
        processed = preprocess_image(image, target_size)
        input_data = np.expand_dims(processed, axis=0)
        pred = model.predict(input_data, verbose=0)
        
        # Extract prediction value
        if isinstance(pred, (list, np.ndarray)):
            if len(pred.shape) == 2 and pred.shape[1] == 2:
                prob = float(pred[0][1])  # Tumor probability
            else:
                prob = float(pred[0][0])
        else:
            prob = float(pred)
    
    # Apply calibration for better separation
    if prob > 0.5:
        # Boost high predictions
        prob = min(0.98, prob + (prob - 0.5) * 0.3)
    else:
        # Lower low predictions
        prob = max(0.02, prob - (0.5 - prob) * 0.3)
    
    # Ensure probability is in valid range
    prob = np.clip(prob, 0.0, 1.0)
    
    return prob