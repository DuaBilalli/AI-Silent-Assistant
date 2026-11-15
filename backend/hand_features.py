import cv2
import mediapipe as mp # lib e google qe ndjek doren
from mediapipe.tasks import python 
from mediapipe.tasks.python import vision # pjeset e api
from pathlib import Path
import numpy as np

# https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task

MODEL_PATH = Path(__file__).parent.parent / "models" / "hand_landmarker.task"

# print(MODEL_PATH.exists()) - test per me kontrollu modelin

base_options = python.BaseOptions(model_asset_path=str(MODEL_PATH))
# i tregon mediapipe-it ku eshte modeli
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=1 # vetem 1 dore
)
detector = vision.HandLandmarker.create_from_options(options)
# e gjen doren

def get_landmarks(frame):
    # gjen pikat dmth merr nje frame nga kamera dhe kthen 21 pikat
    
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    # opencv i run ngjyat si bgr ndersa mdiapipe pret rgb
    
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = detector.detect(mp_image)

    if not result.hand_landmarks: #nese lista duarve eshte bosh
        return None

    hand = result.hand_landmarks[0]
    return [(p.x,p.y) for p in hand]

def normalize(points):
    pts = np.array(points)
    pts = pts - pts[0] #kudo qe eshte kyci dores bohet 0,0

    max_value = np.max(np.abs(pts)) # gjen vleren max dmth largesine me te madhe
    if max_value > 0:
        pts = pts/max_value # t gjitha vlerat bohen -1,1 psh ska lidhje a e ki ma afer a ma larg kameres

    return pts.flatten() # e kthen tabelen [[x,y],[a,b]..] ne nje list te vetme [x,y,a,b,..]

