import base64
import cv2
import numpy as np
import joblib
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS
from hand_features import get_landmarks, normalize

MODEL_PATH = Path(__file__).parent.parent / "models" / "sign_model.pkl"
model = joblib.load(MODEL_PATH)

app = Flask(__name__) #krijon serverin
CORS(app) # me leju leximin

# endpoint-i health
@app.route("/health")
def health():
    return jsonify({"status": "ok"})

# endpoint-i predict
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    image_b64 = data["image"].split(",")[1]
    img_bytes = base64.b64decode(image_b64)
    arr = np.frombuffer(img_bytes, dtype=np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)

    points = get_landmarks(frame)
    if points is None:
        return jsonify({"hand": False})
    features = normalize(points)
    probs = model.predict_proba([features])[0]
    best = probs.argmax()

    return jsonify({
        "hand": True,
        "letter": str(model.classes_[best]),
        "confidence": float(probs[best]),
        "landmarks": points
    })

if __name__ == "__main__":
    app.run(port=5000, debug=True)