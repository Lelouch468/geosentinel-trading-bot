import streamlit as st
import os

st.set_page_config(
    page_title="GeoSentinel AI Trader",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
css_path = os.path.join(os.path.dirname(__file__), 'styles', 'main.css')
if os.path.exists(css_path):
    with open(css_path) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

st.title("GeoSentinel AI Crypto Trading Assistant")
st.markdown("---")

st.write("""
Welcome to GeoSentinel. This AI-powered assistant combines technical analysis, 
geopolitical sentiment, and historical vector memory to generate trading signals.

### Core Features:
- **Live Trading & Paper Trading**: Safe by default.
- **Multi-Modal Sentiment**: Reddit, X/Twitter, and Google News.
- **ChromaDB Vector Memory**: Learns from every past trade.
- **Gemini 3.1 Pro Engine**: Advanced reasoning and risk management.

Select a page from the sidebar to begin.
""")

# Display high-level stats
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Status", value="Online", delta="Paper Mode")
with col2:
    st.metric(label="Memory Size", value="Initializing...", delta=None)
with col3:
    st.metric(label="Last Signal", value="HOLD", delta="Neutral")
