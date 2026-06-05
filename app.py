import os
import json
import numpy as np
import onnxruntime as ort
from flask import Flask, request, render_template, jsonify
from PIL import Image

app = Flask(__name__)

# Konfigurasi
MODEL_PATH = "mobilevit_skripsi.onnx"
IMG_SIZE = 256
CLASSES = ['basophil', 'eosinophil', 'erythroblast', 'ig', 'lymphocyte', 'monocyte', 'neutrophil', 'platelet']

# Load Model ONNX (Global Session)
print(f"Loading model from {MODEL_PATH}...")
try:
    if os.path.exists(MODEL_PATH):
        ort_session = ort.InferenceSession(MODEL_PATH)
        print("Model loaded successfully!")
    else:
        ort_session = None
        print(f"WARNING: Model file not found at {MODEL_PATH}")
except Exception as e:
    ort_session = None
    print(f"Error loading model: {e}")

def preprocess_image(image):
    """
    Preprocess image to match MobileViT training:
    1. Resize to (256, 256)
    2. Convert to Tensor-like (C, H, W)
    3. Normalize (Mean=[0.485, 0.456, 0.406], Std=[0.229, 0.224, 0.225])
    """
    # 1. Resize
    image = image.resize((IMG_SIZE, IMG_SIZE))
    
    # 2. Convert to Numpy & Normalize
    img_np = np.array(image).astype(np.float32) / 255.0 # Scale 0-1
    
    # Normalize (Standard ImageNet mean/std)
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    img_np = (img_np - mean) / std
    
    # 3. Transpose (H, W, C) -> (C, H, W) & Add Batch Dimension -> (1, C, H, W)
    img_np = img_np.transpose(2, 0, 1)
    img_np = np.expand_dims(img_np, axis=0)
    
    return img_np

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if not ort_session:
        return jsonify({'error': 'Model not loaded correctly.'}), 500
        
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
        
    try:
        # Buka Gambar
        image = Image.open(file.stream).convert('RGB')
        
        # Preprocess
        input_tensor = preprocess_image(image)
        
        # Inference ONNX
        input_name = ort_session.get_inputs()[0].name
        outputs = ort_session.run(None, {input_name: input_tensor})
        
        # Post-process Logits -> Softmax
        logits = outputs[0][0]
        probs = np.exp(logits) / np.sum(np.exp(logits)) # Softmax manual
        
        # Get Top Prediction
        pred_idx = np.argmax(probs)
        confidence = float(probs[pred_idx])
        class_name = CLASSES[pred_idx]
        
        # Get All Probabilities for chart
        all_probs = {cls: float(prob) for cls, prob in zip(CLASSES, probs)}
        
        return jsonify({
            'class': class_name,
            'confidence': f"{confidence*100:.2f}%",
            'confidence_score': confidence,
            'all_probs': all_probs
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)
