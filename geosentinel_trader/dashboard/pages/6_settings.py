import streamlit as st
import os

st.title("Settings")

st.subheader("Trading Mode")
st.write("Current Mode: **PAPER TRADING**")
st.info("To enable live trading, edit `config.py` and set `PAPER_TRADING = False`.")

st.subheader("API Keys")
st.write("API keys are loaded from the `.env` file.")
st.write(f"Gemini API Key: {'Configured' if os.getenv('GEMINI_API_KEY') else 'Missing'}")
st.write(f"Binance API Key: {'Configured' if os.getenv('BINANCE_API_KEY') else 'Missing'}")
st.write(f"Reddit Client ID: {'Configured' if os.getenv('REDDIT_CLIENT_ID') else 'Missing'}")
st.write(f"Twitter Bearer Token: {'Configured' if os.getenv('TWITTER_BEARER_TOKEN') else 'Missing'}")

st.subheader("Risk Management")
st.write("Max Risk Per Trade: **2.0%**")
st.write("Daily Loss Circuit Breaker: **-5.0%**")
st.info("These are hardcoded safety limits in `config.py`.")

st.subheader("Data Management")
if st.button("Run Setup Wizard"):
    st.write("Please run `python setup_wizard.py` from the command line to initialize historical data.")
