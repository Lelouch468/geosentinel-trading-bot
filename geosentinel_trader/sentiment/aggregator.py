import datetime
from sentiment.reddit_scraper import fetch_reddit_sentiment
from sentiment.twitter_scraper import fetch_twitter_sentiment
from sentiment.google_scraper import fetch_google_news_sentiment

# ─────────────────────────────────────────────
# GEOPOLITICAL + MARKET SEARCH QUERIES
# Grouped into 3 themed batches for focused analysis
# ─────────────────────────────────────────────

MACRO_QUERIES = [
    "federal reserve interest rate decision bitcoin impact",
    "US dollar index DXY crypto market correlation today",
    "inflation CPI PPI data cryptocurrency reaction",
    "recession fear risk off bitcoin selloff today",
    "bond yields rising falling crypto market impact",
    "jobs report NFP federal reserve crypto reaction"
]

GEO_REG_QUERIES = [
    "geopolitical war conflict bitcoin safe haven demand",
    "US China trade war tariffs crypto market impact",
    "government sanctions countries crypto bitcoin usage",
    "election results crypto regulation policy news",
    "SEC CFTC bitcoin ethereum ruling lawsuit today",
    "bitcoin ETF approval rejection inflows outflows today",
    "crypto regulation bill congress legislation news",
    "stablecoin USDT USDC regulation news today",
    "China India Russia crypto ban regulation news",
    "EU MiCA cryptocurrency regulation update"
]

MARKET_QUERIES = [
    "BlackRock Fidelity MicroStrategy bitcoin purchase news",
    "institutional crypto adoption investment today",
    "crypto exchange hack collapse bankruptcy news",
    "bitcoin whale large transaction movement news",
    "crypto liquidation cascade market crash today",
    "bitcoin halving mining difficulty network news",
    "ethereum upgrade defi exploit hack news today",
    "bitcoin price prediction analyst forecast today",
    "crypto market sentiment fear greed today",
    "Elon Musk celebrity crypto tweet news today"
]


def aggregate_sentiment(reddit_query: str, twitter_query: str, google_query: str) -> dict:
    """
    Aggregates sentiment from Reddit, Twitter, and Gemini Live Search.

    Gemini runs 3 focused searches covering:
      - Macro economy (Fed, inflation, DXY, recession)
      - Geopolitical & regulatory (wars, bans, SEC, ETF)
      - Market events (institutions, whales, hacks, on-chain)

    Weights adjust automatically based on which sources are available.
    """

    # ── Reddit ────────────────────────────────
    reddit_data = fetch_reddit_sentiment(
        reddit_query,
        ["CryptoCurrency", "Bitcoin", "CryptoMarkets", "investing", "worldnews"],
        limit=20
    )
    reddit_score = reddit_data.get('sentiment_score', 0)
    reddit_available = reddit_data.get('posts_analyzed', 0) > 0

    # ── Twitter / X ───────────────────────────
    twitter_data = fetch_twitter_sentiment(twitter_query, max_results=50)
    twitter_score = twitter_data.get('sentiment_score', 0)
    twitter_available = twitter_data.get('posts_analyzed', 0) > 0

    # ── Gemini Live Search — 3 focused batches ─
    print("Running Gemini Search: Macro economy...")
    macro_data = fetch_google_news_sentiment(
        " | ".join(MACRO_QUERIES), num_results=6
    )

    print("Running Gemini Search: Geopolitical & regulatory...")
    geo_data = fetch_google_news_sentiment(
        " | ".join(GEO_REG_QUERIES), num_results=6
    )

    print("Running Gemini Search: Market events & institutions...")
    market_data = fetch_google_news_sentiment(
        " | ".join(MARKET_QUERIES), num_results=6
    )

    # Weighted average across the 3 Gemini searches
    # Macro carries most weight as it drives biggest price moves
    macro_score  = macro_data.get('sentiment_score', 0)
    geo_score    = geo_data.get('sentiment_score', 0)
    market_score = market_data.get('sentiment_score', 0)

    google_score = (
        macro_score  * 0.40 +
        geo_score    * 0.35 +
        market_score * 0.25
    )

    google_available = (
        macro_data.get('posts_analyzed', 0) +
        geo_data.get('posts_analyzed', 0) +
        market_data.get('posts_analyzed', 0)
    ) > 0

    # ── Dynamic weighting by available sources ─
    if reddit_available and twitter_available:
        overall_score = (
            reddit_score  * 0.25 +
            twitter_score * 0.30 +
            google_score  * 0.45
        )
        sources_active = 3
    elif reddit_available and not twitter_available:
        overall_score = (
            reddit_score * 0.35 +
            google_score * 0.65
        )
        sources_active = 2
    elif twitter_available and not reddit_available:
        overall_score = (
            twitter_score * 0.40 +
            google_score  * 0.60
        )
        sources_active = 2
    else:
        # Gemini Search only — full weight
        overall_score = google_score
        sources_active = 1

    # ── Sentiment label ────────────────────────
    def get_label(score):
        if score >  0.6:  return "VERY BULLISH"
        elif score >  0.2:  return "BULLISH"
        elif score > -0.2:  return "NEUTRAL"
        elif score > -0.6:  return "BEARISH"
        else:               return "VERY BEARISH"

    label = get_label(overall_score)

    # ── Confidence ─────────────────────────────
    total_analyzed = (
        reddit_data.get('posts_analyzed', 0) +
        twitter_data.get('posts_analyzed', 0) +
        macro_data.get('posts_analyzed', 0) +
        geo_data.get('posts_analyzed', 0) +
        market_data.get('posts_analyzed', 0)
    )
    base_confidence = 0.5 if google_available else 0.1
    confidence = min(base_confidence + (total_analyzed / 150.0), 1.0)

    # ── Top geopolitical events ────────────────
    # Pull best events from all 3 Gemini searches + social sources
    top_events = []

    for source in [geo_data, macro_data, market_data]:
        events = source.get('top_geopolitical_events', [])
        top_events.extend(events[:2])

    if reddit_available and reddit_data.get('top_posts'):
        for p in reddit_data['top_posts'][:2]:
            if isinstance(p, dict):
                top_events.append(p.get('title', ''))
            elif isinstance(p, str):
                top_events.append(p)

    if twitter_available and twitter_data.get('top_posts'):
        for p in twitter_data['top_posts'][:2]:
            if isinstance(p, dict):
                top_events.append(p.get('text', ''))
            elif isinstance(p, str):
                top_events.append(p)

    # Fallback to raw headlines if no events found
    if not top_events:
        for source in [geo_data, macro_data, market_data]:
            top_events.extend(source.get('top_posts', [])[:2])

    # Clean empty strings and deduplicate
    top_events = list(dict.fromkeys(
        [e for e in top_events if e and len(e) > 5]
    ))[:8]

    # ── Gemini news summaries ──────────────────
    gemini_summaries = {
        'macro':       macro_data.get('summary', ''),
        'geopolitical': geo_data.get('summary', ''),
        'market':      market_data.get('summary', '')
    }

    # ── Terminal summary ───────────────────────
    print(f"\n{'─'*60}")
    print(f"SENTIMENT SUMMARY")
    print(f"{'─'*60}")
    print(f"Overall Score : {overall_score:+.2f} → {label}")
    print(f"Sources Active: {sources_active}/3")
    print(f"  Macro       : {macro_score:+.2f} | {macro_data.get('summary', 'N/A')[:70]}")
    print(f"  Geo/Reg     : {geo_score:+.2f} | {geo_data.get('summary', 'N/A')[:70]}")
    print(f"  Market      : {market_score:+.2f} | {market_data.get('summary', 'N/A')[:70]}")
    print(f"  Reddit      : {'N/A' if not reddit_available else f'{reddit_score:+.2f}'}")
    print(f"  Twitter     : {'N/A' if not twitter_available else f'{twitter_score:+.2f}'}")
    if top_events:
        print(f"Top Event     : {top_events[0][:90]}")
    print(f"{'─'*60}\n")

    return {
        'overall_score': overall_score,
        'label': label,
        'confidence': confidence,
        'sources_active': sources_active,
        'top_geopolitical_events': top_events,
        'gemini_summaries': gemini_summaries,
        'source_scores': {
            'macro':   macro_score,
            'geo_reg': geo_score,
            'market':  market_score,
            'reddit':  reddit_score if reddit_available else 'N/A',
            'twitter': twitter_score if twitter_available else 'N/A',
            'google':  google_score
        },
        'last_updated': datetime.datetime.now().isoformat()
    }