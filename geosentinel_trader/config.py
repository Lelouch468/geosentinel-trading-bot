import os
from dotenv import load_dotenv

load_dotenv()

# TRADING MODES
PAPER_TRADING = True  # Default to safe paper trading mode

# RISK LIMITS
MAX_RISK_PER_TRADE_PCT = 2.0  # Max 2% portfolio risk per trade
DAILY_LOSS_CIRCUIT_BREAKER_PCT = -5.0  # Stop trading if daily loss hits 5%

# API KEYS (Loaded from .env)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "")
BINANCE_SECRET_KEY = os.getenv("BINANCE_SECRET_KEY", "")

CRYPTOPANIC_API_KEY = os.getenv("CRYPTOPANIC_API_KEY", "")

REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "GeoSentinel/1.0")

TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")

# SENTIMENT CONFIG

# DEFAULT SYMBOLS AND TIMEFRAMES
DEFAULT_SYMBOLS = ["BTC/USDT"]
DEFAULT_TIMEFRAMES = ["1h", "4h"]

# PATHS
DATA_DIR = "data"
HISTORICAL_DIR = os.path.join(DATA_DIR, "historical")
PORTFOLIO_FILE = os.path.join(DATA_DIR, "portfolio.json")
LOGS_DIR = "logs"
SIGNALS_LOG_FILE = os.path.join(LOGS_DIR, "signals.json")
CHROMA_DB_DIR = os.path.join("memory", "chroma_db")

# Create directories if they don't exist
os.makedirs(HISTORICAL_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(CHROMA_DB_DIR, exist_ok=True)
