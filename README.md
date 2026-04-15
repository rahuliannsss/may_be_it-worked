# Fake News Detector AI

A comprehensive fake news detection system with multiple deployment options.

## 🚀 Features

- **Multi-input Analysis**: Support for text, URLs, and YouTube videos
- **Machine Learning**: TF-IDF + Logistic Regression model
- **Real-time Processing**: Fast analysis with confidence scores
- **User Management**: Registration and login system
- **History Tracking**: Save and review past analyses
- **Multiple Deployment Options**: Full-stack web app or Streamlit app

## 📋 Available Versions

### 1. Full-Stack Web App (FastAPI + React)
- Backend: FastAPI with SQLite database
- Frontend: React with Vite
- Run locally with: `python backend/app.py` and `npm start`

### 2. Streamlit App (Recommended for Deployment)
- Single Python file deployment
- Easy to deploy on Streamlit Cloud
- All functionality in one app

## 🛠️ Local Setup

### Prerequisites
- Python 3.8+
- Node.js (for full-stack version)

### Streamlit Version (Easiest)
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

### Full-Stack Version

```bash
cd frontend
npm install
npm start
```

## 🌐 Streamlit Cloud Deployment

1. **Create GitHub Repository**
   - Go to [GitHub.com](https://github.com)
   - Create new repository: `fake-news-detector-ai`
   - Don't initialize with README

2. **Push Code to GitHub**
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/fake-news-detector-ai.git
   git push -u origin master
   ```

3. **Deploy on Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Connect your GitHub account
   - Select the repository and `streamlit_app.py` as main file
   - Click Deploy!

> Streamlit Cloud gives you a free public domain like `https://<your-username>-<repo>.streamlit.app`

## 📊 Model Details

- **Algorithm**: Logistic Regression with TF-IDF vectorization
- **Training Data**: News articles labeled as REAL/FAKE
- **Features**: N-grams (1-2 words), stop word removal
- **Accuracy**: ~85% on test set

## 🔧 API Endpoints (Full-Stack Version)

- `POST /predict` - Analyze content
- `POST /signup` - User registration
- `POST /login` - User authentication
- `GET /history` - Get user's analysis history

## 📝 Usage

1. **Text Analysis**: Paste news article text
2. **URL Analysis**: Enter news website URL
3. **YouTube Analysis**: Provide YouTube video URL
4. **Results**: Get REAL/FAKE prediction with confidence score

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

MIT License - feel free to use and modify.
