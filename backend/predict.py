import cv2
import joblib
from pathlib import Path
from hand_features import get_landmarks, normalize

MODEL_PATH = Path(__file__).parent.parent / "models" / "sign_model.pkl"
model = joblib.load(MODEL_PATH)

THRESHOLD = 0.6 # modeli duhet te jete 60% i sigurte per te shfaqur shkronjen

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Kamera nuk u hap")
    exit()

while True:
    ok, frame = cap.read()
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    points = get_landmarks(frame)

    if points is not None:
        h, w = frame.shape[:2]
        for x, y in  points:
            cx, cy = int(x*w), int(y*h)
            cv2.circle(frame, (cx,cy), 5, (255,0,0), -1)

        features = normalize(points)
        probs = model.predict_proba([features])[0]

        best = probs.argmax() #pozicionin e vleres me te madhe
        letter = model.classes_[best] #e kthen pozicionin ne shkronje
        confidence = probs[best] #besueshmeria

        if confidence>=THRESHOLD:
            text = f"{letter} {confidence: .0%}" #formaton psh 94%
            cv2.putText(frame, text, (10,60), cv2.FONT_HERSHEY_SIMPLEX, 2, (255,0,0), 3)

    cv2.imshow("Collect", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:
        break

cap.release()
cv2.DestroyAllWindows()

