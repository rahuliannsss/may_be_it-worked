import re
import requests
from bs4 import BeautifulSoup
from youtube_transcript_api import YouTubeTranscriptApi
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

STOPWORDS = set(ENGLISH_STOP_WORDS)


def _normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def preprocess_text(raw_text: str) -> str:
    if not isinstance(raw_text, str):
        return ""
    normalized = _normalize_text(raw_text)
    tokens = [token for token in normalized.split() if token not in STOPWORDS and len(token) > 1]
    return " ".join(tokens)


def extract_text_from_url(url: str) -> str:
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0 Safari/537.36"
        }
        session = requests.Session()
        session.max_redirects = 5
        response = session.get(url, timeout=12, headers=headers, allow_redirects=True)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.extract()

        # Try multiple selectors for content extraction
        content_selectors = [
            # Standard article content
            "article p",
            "article",
            ".article-content p",
            ".article-body p",
            ".content p",
            ".post-content p",
            ".entry-content p",
            # Generic paragraphs
            "p",
            # News-specific selectors
            ".story-body p",
            ".article-text p",
            ".news-content p",
            # Fallback to any text content
            "div",
            "span"
        ]

        article_text = ""

        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                texts = []
                for elem in elements:
                    text = elem.get_text(" ", strip=True)
                    if text and len(text) > 20:  # Filter out very short texts
                        texts.append(text)
                if texts:
                    article_text = "\n\n".join(texts)
                    break

        # If still no content, try getting all text from body
        if not article_text.strip():
            body = soup.find('body')
            if body:
                article_text = body.get_text(" ", strip=True)

        if not article_text.strip():
            raise ValueError("No article content found on the page.")

        # Clean up the text
        article_text = re.sub(r'\s+', ' ', article_text).strip()

        return article_text

    except Exception as exc:
        raise ValueError(f"Unable to scrape URL content: {exc}")



def _extract_youtube_id(url: str) -> str:
    patterns = [
        r"(?:v=|\/videos\/|embed\/|youtu\.be\/)([A-Za-z0-9_-]{11})",
        r"([A-Za-z0-9_-]{11})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    raise ValueError("Could not parse a valid YouTube video ID.")


def extract_text_from_video(url: str) -> str:
    try:
        video_id = _extract_youtube_id(url)
        transcript = YouTubeTranscriptApi().fetch(video_id)
        transcript_items = transcript.to_raw_data()
        combined = " ".join(item["text"] for item in transcript_items)
        if not combined.strip():
            raise ValueError("Transcript was empty.")
        return combined
    except Exception as exc:
        raise ValueError(f"Unable to extract transcript: {exc}")


def get_model_explanation(processed_text: str, vectorizer, prediction: str) -> str:
    if not processed_text:
        return "No explanation available."
    feature_matrix = vectorizer.transform([processed_text])
    if feature_matrix.nnz == 0:
        return "No high-impact keywords could be extracted."
    feature_names = vectorizer.get_feature_names_out()
    row = feature_matrix.toarray()[0]
    top_indices = row.argsort()[::-1][:5]
    top_keywords = [feature_names[i] for i in top_indices if row[i] > 0]
    if not top_keywords:
        return "No high-impact keywords could be extracted."
    return f"Keywords that influenced the model: {', '.join(top_keywords)}."
