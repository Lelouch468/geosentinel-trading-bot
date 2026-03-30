# GeoSentinel — AI Crypto Trading Assistant

GeoSentinel is a full-stack AI-powered crypto trading assistant that combines technical analysis, geopolitical sentiment, and historical vector memory to generate trading signals using Google Gemini 3.1 Pro.

## Features
- **Live & Paper Trading**: Safe defaults with virtual portfolio.
- **Multi-Modal Sentiment**: Analyzes Reddit, X/Twitter, and Google News.
- **ChromaDB Vector Memory**: Learns from historical data and past trades.
- **Gemini 3.1 Pro Engine**: Advanced reasoning and risk management.
- **Streamlit Dashboard**: Professional interface for monitoring and backtesting.

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   - Copy `.env.example` to `.env`
   - Fill in your API keys (Gemini, Binance, Reddit, Twitter, SerpAPI)

3. **Initialize Memory**:
   Run the setup wizard to download historical data and populate ChromaDB:
   ```bash
   streamlit run setup_wizard.py
   ```

4. **Run the Dashboard**:
   ```bash
   streamlit run dashboard/app.py
   ```

5. **Run the Trading Bot**:
   In a separate terminal, start the main trading loop:
   ```bash
   python main.py
   ```

## Safety Defaults
- Paper trading is ON by default.
- Max 2% portfolio risk per trade.
- Daily loss circuit breaker at 5%.
- To enable live trading, edit `config.py` and set `PAPER_TRADING = False`.
