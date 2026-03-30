import time
import schedule
from config import DEFAULT_SYMBOLS, DEFAULT_TIMEFRAMES, PAPER_TRADING
from data.collector import fetch_live_ohlcv, fetch_fear_greed
from memory.historical_loader import get_enriched_market_snapshot
from data.indicators import process_historical_data
from sentiment.aggregator import aggregate_sentiment
from ai.gemini_engine import generate_signal
from trading.executor import execute_paper_trade, execute_live_trade, load_portfolio
from trading.position_monitor import check_open_positions
from memory.vector_store import initialize_memory

# ==========================================
# SENTIMENT CACHE CONFIGURATION
# ==========================================
last_sentiment_check = 0
SENTIMENT_COOLDOWN = 1800 # 1800 seconds = 30 minutes
current_sentiment_cache = None

def get_latest_sentiment():
    """Fetches sentiment with a 30-minute cache to save API costs."""
    global last_sentiment_check, current_sentiment_cache
    
    current_time = time.time()
    
    # Only hit the API if 30 minutes have passed or cache is empty
    if current_time - last_sentiment_check > SENTIMENT_COOLDOWN or current_sentiment_cache is None:
        print("Fetching fresh sentiment data... (API COST INCURRED)")
        current_sentiment_cache = aggregate_sentiment("crypto regulation", "bitcoin", "crypto news")
        last_sentiment_check = current_time
    else:
        print("Using cached sentiment data... (FREE)")
        
    return current_sentiment_cache
# ==========================================

def trading_loop():
    """Main trading loop executed periodically."""
    print("Starting trading loop iteration...")
    
    # 1. Fetch Sentiment (Cached to avoid API limits)
    sentiment = get_latest_sentiment()
    
    # 2. Fetch Portfolio State
    portfolio = load_portfolio()
    
    # 3. Process each symbol
    for symbol in DEFAULT_SYMBOLS:
        for tf in DEFAULT_TIMEFRAMES:
            print(f"Analyzing {symbol} on {tf} timeframe...")
            
            # Fetch and process market data
            df = fetch_live_ohlcv(symbol, tf, limit=100)
            if df.empty:
                continue
                
            processed_df = process_historical_data(df)
            if processed_df.empty:
                continue
                
            latest_data = processed_df.iloc[-1].to_dict()
            latest_data['fear_greed'] = fetch_fear_greed()

            # Enrich live snapshot with today's news + trends + sentiment
            latest_data = get_enriched_market_snapshot(latest_data)

            # Generate Signal
            signal_dict = generate_signal(latest_data, sentiment, portfolio)
            print(f"Signal for {symbol}: {signal_dict['signal']} (Confidence: {signal_dict.get('confidence', 0)})")
            
            # Execute Trade
            if PAPER_TRADING:
                execute_paper_trade(signal_dict, symbol)
            else:
                execute_live_trade(signal_dict, symbol)
                
    print("Trading loop iteration complete.")

def run_bot():
    """Initializes and runs the trading bot."""
    print("Initializing GeoSentinel...")
    initialize_memory()
    
    # Schedule tasks
    schedule.every(5).minutes.do(check_open_positions)
    schedule.every(1).hours.do(trading_loop)
    
    print("GeoSentinel is running. Press Ctrl+C to stop.")
    
    # Run once immediately
    check_open_positions()
    trading_loop()
    
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    run_bot()