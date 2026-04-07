from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from backend.database import init_db, save_manual_prediction, get_history, register_user, login_user, get_user
from backend.utils import (
    extract_text_from_url,
    extract_text_from_video,
    preprocess_text,
    get_model_explanation,
)
from backend.model import load_artifacts, model_predict

app = FastAPI(
    title="Fake News Detector AI",
    description="A multi-input fake news detector with text, URL, and YouTube transcript support.",
)

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ARTIFACTS = load_artifacts()

class PredictRequest(BaseModel):
    input: str
    type: str

class PredictResponse(BaseModel):
    prediction: str
    confidence: float
    explanation: Optional[str]
    processed_text: str

class SaveRequest(BaseModel):
    input: str
    type: str
    prediction: str
    confidence: float
    processed_text: Optional[str] = None
    user_id: Optional[int] = None

class SignUpRequest(BaseModel):
    email: str
    password: str
    name: Optional[str] = None

class SignUpResponse(BaseModel):
    user_id: int
    email: str
    name: Optional[str]

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    user_id: int
    email: str
    name: Optional[str]
    token: str

@app.on_event("startup")
def startup_event():
    init_db()

# Also initialize immediately
init_db()

@app.post("/signup", response_model=SignUpResponse)
def signup(request: SignUpRequest):
    if not request.email or not request.password:
        raise HTTPException(status_code=400, detail="Email and password are required.")
    try:
        user_id = register_user(request.email, request.password, request.name)
        user = get_user(user_id)
        return {"user_id": user_id, "email": user["email"], "name": user.get("name")}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/login", response_model=LoginResponse)
def login(request: LoginRequest):
    if not request.email or not request.password:
        raise HTTPException(status_code=400, detail="Email and password are required.")
    try:
        user_id = login_user(request.email, request.password)
        user = get_user(user_id)
        token = f"user_{user_id}_{request.email}"
        return {"user_id": user_id, "email": user["email"], "name": user.get("name"), "token": token}
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))

@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    if not request.input or request.type not in {"text", "url", "video"}:
        raise HTTPException(status_code=400, detail="Input text and valid type are required.")

    try:
        if request.type == "text":
            raw_text = request.input.strip()
        elif request.type == "url":
            raw_text = extract_text_from_url(request.input)
        else:
            raw_text = extract_text_from_video(request.input)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if not raw_text or len(raw_text.strip()) < 20:
        raise HTTPException(status_code=400, detail="Unable to extract enough text from the provided source.")

    processed = preprocess_text(raw_text)
    prediction, confidence = model_predict(processed, ARTIFACTS)
    explanation = get_model_explanation(processed, ARTIFACTS["vectorizer"], prediction)

    return {
        "prediction": prediction,
        "confidence": round(confidence, 4),
        "explanation": explanation,
        "processed_text": processed,
    }

@app.post("/save")
def save(request: SaveRequest):
    if not request.input or request.type not in {"text", "url", "video"}:
        raise HTTPException(status_code=400, detail="Missing required fields for save.")
    processed_text = request.processed_text or ""
    input_id, prediction_id = save_manual_prediction(
        request.type,
        request.input,
        request.prediction,
        request.confidence,
        processed_text,
        request.user_id,
    )
    return {"saved": True, "input_id": input_id, "prediction_id": prediction_id}

@app.get("/history")
def history(user_id: Optional[int] = None):
    return {"history": get_history(user_id)}

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.app:app", host="127.0.0.1", port=5000, reload=True)
