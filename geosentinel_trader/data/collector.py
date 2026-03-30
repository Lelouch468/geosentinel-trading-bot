import ccxt
import pandas as pd
import requests
import time
from datetime import datetime, timedelta
from config import BINANCE_API_KEY, BINANCE_SECRET_KEY, CRYPTOPANIC_API_KEY

# Initialize Binance client
exchange = ccxt.binance({
    'apiKey': BINANCE_API_KEY,
    'secret': BINANCE_SECRET_KEY,
    'enableRateLimit': True,
    
})
exchange.load_markets()
def fetch_live_ohlcv(symbol: str, timeframe: str, limit: int = 100) -> pd.DataFrame:
    """Fetches live OHLCV data from Binance."""
    try:
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        return df
    except Exception as e:
        print(f"Error fetching OHLCV for {symbol}: {e}")
        return pd.DataFrame()

def fetch_live_price(symbol: str) -> float:
    """Fetches the current live price of a symbol."""
    try:
        ticker = exchange.fetch_ticker(symbol)
        return ticker['last']
    except Exception as e:
        print(f"Error fetching live price for {symbol}: {e}")
        return 0.0

def fetch_orderbook_summary(symbol: str, limit: int = 20) -> dict:
    """Fetches order book summary (bids vs asks)."""
    try:
        orderbook = exchange.fetch_order_book(symbol, limit=limit)
        bids = sum([bid[1] for bid in orderbook['bids']])
        asks = sum([ask[1] for ask in orderbook['asks']])
        return {
            'total_bids': bids,
            'total_asks': asks,
            'bid_ask_ratio': bids / asks if asks > 0 else 1.0
        }
    except Exception as e:
        print(f"Error fetching orderbook for {symbol}: {e}")
        return {'total_bids': 0, 'total_asks': 0, 'bid_ask_ratio': 1.0}

def fetch_fear_greed() -> dict:
    """Fetches the Crypto Fear & Greed Index."""
    try:
        response = requests.get("https://api.alternative.me/fng/")
        data = response.json()
        if data and 'data' in data and len(data['data']) > 0:
            return {
                'value': int(data['data'][0]['value']),
                'classification': data['data'][0]['value_classification']
            }
    except Exception as e:
        print(f"Error fetching Fear & Greed index: {e}")
    return {'value': 50, 'classification': 'Neutral'}

def download_binance_history(symbol: str, timeframe: str, start_date: str) -> pd.DataFrame:
    """Downloads historical data from Binance."""
    try:
        since = exchange.parse8601(start_date + 'T00:00:00Z')
        all_ohlcv = []
        while True:
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, since=since, limit=1000)
            if not len(ohlcv):
                break
            since = ohlcv[-1][0] + 1
            all_ohlcv += ohlcv
            if len(ohlcv) < 1000:
                break
        df = pd.DataFrame(all_ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        return df
    except Exception as e:
        print(f"Error downloading history for {symbol}: {e}")
        return pd.DataFrame()

_fg_cache = None

def fetch_fear_greed_history(limit: int = 365) -> dict:
    """Fetches historical Fear & Greed index data and caches it."""
    global _fg_cache
    if _fg_cache is not None:
        return _fg_cache
    
    try:
        url = f"https://api.alternative.me/fng/?limit={limit}&format=json"
        response = requests.get(url)
        data = response.json()
        
        result = {}
        if data and 'data' in data:
            for item in data['data']:
                date_str = datetime.utcfromtimestamp(int(item['timestamp'])).strftime('%Y-%m-%d')
                result[date_str] = {
                    "value": int(item['value']),
                    "classification": item['value_classification']
                }
        _fg_cache = result
        return result
    except Exception as e:
        print(f"Warning: Failed to fetch Fear & Greed history: {e}")
        return {}

def fetch_cryptopanic_history(date_str: str, api_key: str = "") -> dict:
    """
    Fetches LIVE/RECENT news from CryptoPanic.
    NOTE: CryptoPanic free API only returns recent posts — it does not support
    fetching posts from specific historical dates. This function is only useful
    for live/today signals. For historical loading, it returns empty results
    gracefully so the loader continues without crashing.
    """
    # For historical dates (older than 2 days), return empty gracefully
    # This avoids 730+ slow API calls that would all return empty anyway
    try:
        today = datetime.utcnow().date()
        target = datetime.strptime(date_str, "%Y-%m-%d").date()
        days_ago = (today - target).days
        if days_ago > 2:
            # Historical date — CryptoPanic won't have it, skip silently
            return {"headlines": [], "sentiment_score": 0.0, "article_count": 0}
    except Exception:
        return {"headlines": [], "sentiment_score": 0.0, "article_count": 0}

    # Only call API for recent/live dates
    time.sleep(0.3)
    try:
        url = "https://cryptopanic.com/api/v1/posts/"
        params = {
            "currencies": "BTC",
            "kind": "news",
            "public": "true"
        }
        if api_key:
            params["auth_token"] = api_key

        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        headlines = []
        total_sentiment = 0.0
        article_count = 0

        if "results" in data:
            for post in data["results"][:20]:
                headlines.append(post.get("title", ""))
                votes = post.get("votes", {})
                positive = votes.get("positive", 0)
                negative = votes.get("negative", 0)
                score = (positive - negative) / max(positive + negative, 1)
                total_sentiment += score
                article_count += 1

        avg_sentiment = total_sentiment / article_count if article_count > 0 else 0.0
        return {
            "headlines": headlines[:5],
            "sentiment_score": avg_sentiment,
            "article_count": article_count
        }
    except Exception as e:
        print(f"Warning: Failed to fetch CryptoPanic live news: {e}")
        return {"headlines": [], "sentiment_score": 0.0, "article_count": 0}

_trends_cache = None

def fetch_google_trends_history(keyword: str = "bitcoin", timeframe: str = "today 5-y") -> dict:
    """Fetches Google Trends data and caches it, expanding weekly data to daily."""
    global _trends_cache
    if _trends_cache is not None:
        return _trends_cache
        
    try:
        from pytrends.request import TrendReq
        
        pytrends = TrendReq(hl='en-US', tz=0)
        pytrends.build_payload(kw_list=[keyword], timeframe=timeframe, geo='')
        df = pytrends.interest_over_time()
        
        result = {}
        if not df.empty and keyword in df.columns:
            for index, row in df.iterrows():
                score = int(row[keyword])
                for i in range(7):
                    day = index + timedelta(days=i)
                    result[day.strftime('%Y-%m-%d')] = score
                    
        _trends_cache = result
        return result
    except Exception as e:
        print(f"Warning: Failed to fetch Google Trends history: {e}")
        return {}
