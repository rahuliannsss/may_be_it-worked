import csv
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "news_dataset.csv"
MODEL_DIR = ROOT / "backend" / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
MODEL_PATH = MODEL_DIR / "model.pkl"
VECTORIZER_PATH = MODEL_DIR / "vectorizer.pkl"

SAMPLE_ROWS = [
    {"text": "President signs new economic relief plan to help small businesses.", "label": "REAL"},
    {"text": "Local researchers confirm that the moon is going to fall on Earth next month.", "label": "FAKE"},
    {"text": "Scientists discover a reliable drug that lowers blood pressure without side effects.", "label": "REAL"},
    {"text": "Celebrity endorsement proves that drinking seawater cures diabetes instantly.", "label": "FAKE"},
    {"text": "City council votes to improve public transit and fund park renovations.", "label": "REAL"},
    {"text": "Ancient pyramid hidden beneath supermarket is discovered by drone footage.", "label": "FAKE"},
    {"text": "Education board approves expanded scholarship programs for undergraduates.", "label": "REAL"},
    {"text": "Researchers have a secret ingredient to become invisible at will.", "label": "FAKE"},
    {"text": "Health officials report a drop in flu cases due to better vaccination outreach.", "label": "REAL"},
    {"text": "New study shows eating chocolate cake every day doubles your lifespan.", "label": "FAKE"},
]


def load_dataset():
    if DATA_PATH.exists():
        print(f"Loading dataset from {DATA_PATH}")
        df = pd.read_csv(DATA_PATH)
        if "text" not in df.columns or "label" not in df.columns:
            raise ValueError("Dataset must contain 'text' and 'label' columns.")
        return df[["text", "label"]].dropna()

    print("No dataset found. Using fallback sample data.")
    return pd.DataFrame(SAMPLE_ROWS)


def train():
    df = load_dataset()
    df["label"] = df["label"].astype(str).str.upper()
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"].values
    )

    vectorizer = TfidfVectorizer(max_features=10000, stop_words="english", ngram_range=(1, 2))
    model = LogisticRegression(max_iter=1000, solver="liblinear")

    pipeline = Pipeline([("tfidf", vectorizer), ("clf", model)])
    pipeline.fit(X_train, y_train)

    accuracy = pipeline.score(X_test, y_test)
    print(f"Training complete. Test accuracy: {accuracy:.4f}")

    joblib.dump(pipeline.named_steps["clf"], MODEL_PATH)
    joblib.dump(pipeline.named_steps["tfidf"], VECTORIZER_PATH)
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved vectorizer to {VECTORIZER_PATH}")


if __name__ == "__main__":
    train()
