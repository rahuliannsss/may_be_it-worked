import streamlit as st
import requests
import json
from pathlib import Path
import sys
import os

# Add backend to path for imports
sys.path.append(str(Path(__file__).parent / "backend"))

from backend.model import load_artifacts, model_predict
from backend.utils import (
    extract_text_from_url,
    extract_text_from_video,
    preprocess_text,
    get_model_explanation,
)

# Load the model artifacts
ARTIFACTS = load_artifacts()

# Streamlit app configuration
st.set_page_config(
    page_title="Fake News Detector AI",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .prediction-box {
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border: 2px solid;
    }
    .real-news {
        background-color: #d4edda;
        border-color: #c3e6cb;
        color: #155724;
    }
    .fake-news {
        background-color: #f8d7da;
        border-color: #f5c6cb;
        color: #721c24;
    }
    .confidence-meter {
        margin: 1rem 0;
    }
    .feature-highlight {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown('<div class="main-header">📰 Fake News Detector AI</div>', unsafe_allow_html=True)

    st.markdown("""
    **Multi-input fake news detector** with support for text, URLs, and YouTube videos.
    Uses machine learning to analyze content and provide confidence scores.
    """)

    # Sidebar for input type selection
    st.sidebar.title("🔍 Analysis Options")
    input_type = st.sidebar.radio(
        "Choose input type:",
        ["Text", "URL", "YouTube Video"],
        help="Select the type of content you want to analyze"
    )

    # Main content area
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader(f"📝 Enter {input_type}")

        if input_type == "Text":
            user_input = st.text_area(
                "Enter the news text to analyze:",
                height=200,
                placeholder="Paste your news article text here..."
            )

        elif input_type == "URL":
            user_input = st.text_input(
                "Enter news article URL:",
                placeholder="https://example.com/news-article"
            )

        else:  # YouTube Video
            user_input = st.text_input(
                "Enter YouTube video URL:",
                placeholder="https://www.youtube.com/watch?v=VIDEO_ID"
            )

        analyze_button = st.button("🔍 Analyze Content", type="primary", use_container_width=True)

    with col2:
        st.subheader("📊 Analysis Results")

        if 'prediction' not in st.session_state:
            st.session_state.prediction = None

        if st.session_state.prediction:
            result = st.session_state.prediction

            # Prediction result box
            if result['prediction'].upper() == 'REAL':
                st.markdown(f"""
                <div class="prediction-box real-news">
                    <h3>✅ REAL NEWS</h3>
                    <p><strong>Confidence:</strong> {result['confidence']:.1%}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="prediction-box fake-news">
                    <h3>❌ FAKE NEWS</h3>
                    <p><strong>Confidence:</strong> {result['confidence']:.1%}</p>
                </div>
                """, unsafe_allow_html=True)

            # Confidence meter
            st.markdown('<div class="confidence-meter">', unsafe_allow_html=True)
            st.progress(result['confidence'])
            st.markdown('</div>', unsafe_allow_html=True)

            # Explanation
            if result.get('explanation'):
                st.markdown('<div class="feature-highlight">', unsafe_allow_html=True)
                st.markdown("**🔍 Key Indicators:**")
                st.write(result['explanation'])
                st.markdown('</div>', unsafe_allow_html=True)

            # Processed text preview
            with st.expander("📄 Processed Text Preview"):
                st.write(result.get('processed_text', 'No processed text available'))

        else:
            st.info("👆 Enter content above and click 'Analyze Content' to see results")

    # Analysis logic
    if analyze_button and user_input.strip():
        with st.spinner("🔄 Analyzing content..."):
            try:
                # Process based on input type
                if input_type == "Text":
                    raw_text = user_input.strip()
                elif input_type == "URL":
                    raw_text = extract_text_from_url(user_input)
                    st.success(f"✅ Successfully extracted text from URL ({len(raw_text)} characters)")
                else:  # YouTube
                    raw_text = extract_text_from_video(user_input)
                    st.success(f"✅ Successfully extracted transcript ({len(raw_text)} characters)")

                if not raw_text or len(raw_text.strip()) < 20:
                    st.error("❌ Unable to extract enough text from the provided source. Please try different content.")
                    return

                # Preprocess and predict
                processed = preprocess_text(raw_text)
                prediction, confidence = model_predict(processed, ARTIFACTS)
                explanation = get_model_explanation(processed, ARTIFACTS["vectorizer"], prediction)

                # Store result
                st.session_state.prediction = {
                    'prediction': prediction,
                    'confidence': round(confidence, 4),
                    'explanation': explanation,
                    'processed_text': processed[:500] + "..." if len(processed) > 500 else processed
                }

                st.rerun()

            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                st.info("💡 Try checking your input or trying a different source.")

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <small>Built with Streamlit • Powered by Machine Learning</small>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()