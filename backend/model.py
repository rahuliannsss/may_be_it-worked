import joblib
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer

MODEL_PATH = Path(__file__).resolve().parent / "models" / "model.pkl"
VECTORIZER_PATH = Path(__file__).resolve().parent / "models" / "vectorizer.pkl"


def load_artifacts():
    if not MODEL_PATH.exists() or not VECTORIZER_PATH.exists():
        raise FileNotFoundError("Model artifacts not found. Run the training script first.")
    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)
    return {"model": model, "vectorizer": vectorizer}


def model_predict(processed_text: str, artifacts):
    vectorizer = artifacts["vectorizer"]
    model = artifacts["model"]
    features = vectorizer.transform([processed_text])
    probabilities = model.predict_proba(features)[0]
    label_index = probabilities.argmax()
    label = model.classes_[label_index]
    confidence = float(probabilities[label_index])
    return label.upper(), confidence
