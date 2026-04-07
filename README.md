# Fake News Detector AI

A complete end-to-end web application with React frontend, FastAPI backend, machine learning model, and SQLite persistence.

## Features
- Multi-input support: text, URL, YouTube video
- Real vs Fake prediction with confidence score
- Explanation keywords
- History persistence in SQLite
- Clean responsive React UI

## Local setup

### 1. Backend

1. Create a Python environment and install backend dependencies:

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

2. Train the model:

```bash
cd ..
python train.py
```

3. Start the API server:

```bash
python backend/app.py
```

The API will run at `http://127.0.0.1:5000`.

### 2. Frontend

1. Install frontend dependencies:

```bash
cd frontend
npm install
```

2. Start the React app:

```bash
npm start
```

3. Open `http://localhost:3000`

### 3. Optional dataset

Place a CSV at `data/news_dataset.csv` with columns `text,label` to train on your own dataset.

## API Endpoints

- `POST /predict` — Returns prediction and confidence
- `POST /save` — Saves analyzed input to SQLite
- `GET /history` — Returns saved history

## Notes

- URL scraping extracts `<p>` text from the page
- YouTube video analysis extracts subtitles via `youtube-transcript-api`
- Prediction uses TF-IDF + Logistic Regression
