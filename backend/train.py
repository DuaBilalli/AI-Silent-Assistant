import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

ROOT = Path(__file__).parent.parent
DATA_PATH = ROOT / "data" / "data.csv"
MODEL_PATH = ROOT / "models" / "sign_model.pkl"

df = pd.read_csv(DATA_PATH, header=None) #sepse csv nuk ka tituj
print(df.shape)
print(df[0].value_counts())

X = df.drop(columns=[0]).values
y = df[0].values

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

model = RandomForestClassifier(n_estimators=200, random_state=41)
model.fit(X_train, y_train) # fit e perdorim per me mesu

y_pred = model.predict(X_test)
print(f"Accuracy: {accuracy_score(y_test, y_pred)}")
print(classification_report(y_test, y_pred))

joblib.dump(model, MODEL_PATH)
