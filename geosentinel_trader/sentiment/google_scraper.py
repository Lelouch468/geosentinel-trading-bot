import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY

BULLISH_KEYWORDS = ["bullish", "buy", "adoption", "approved", "surge",
                    "rally", "positive", "gain", "rise", "record", "ath"]
BEARISH_KEYWORDS = ["crash", "ban", "sell", "fear", "dump", "hack",
                    "regulation", "warning", "collapse", "drop", "loss", "crackdown"]

client_search = genai.Client(api_key=GEMINI_API_KEY)

def fetch_google_news_sentiment(query: str, num_results: int = 10) -> dict:
    """
    Fetches LIVE crypto news sentiment using Gemini's built-in Google Search grounding.
    Gemini searches Google in real time, reads the articles, and returns structured sentiment.
    No extra API key needed — uses the same Gemini key as the trading engine.
    """
    try:
        prompt = f"""
        Use your Google Search tool to search for the LATEST news about:
        "{query} crypto bitcoin"
        
        Search right now and find the {num_results} most recent articles published 
        in the last 24-48 hours. Read their content carefully.
        
        Then respond ONLY in valid JSON with no extra text:
        {{
            "headlines": ["exact headline 1", "exact headline 2", "exact headline 3", 
                         "exact headline 4", "exact headline 5"],
            "bullish_count": 0,
            "bearish_count": 0,
            "neutral_count": 0,
            "sentiment_score": 0.0,
            "top_geopolitical_events": ["event 1", "event 2", "event 3"],
            "summary": "2 sentence summary of what is happening in crypto news right now"
        }}
        
        Scoring rules:
        - sentiment_score ranges from -1.0 (very bearish) to 1.0 (very bullish)
        - 1.0 = ETF approvals, institutional adoption, price all-time highs
        - 0.0 = mixed or neutral news
        - -1.0 = government bans, major hacks, exchange collapses, regulatory crackdowns
        - Count each article as bullish, bearish, or neutral based on its impact on price
        """

        response = client_search.models.generate_content(
            model="gemini-3.1-pro-preview",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            )
        )

        # Strip markdown formatting if present
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]

        data = json.loads(text.strip())

        total = (data.get('bullish_count', 0) +
                 data.get('bearish_count', 0) +
                 data.get('neutral_count', 0))

        print(f"Gemini Search found {total} articles | "
              f"Score: {data.get('sentiment_score', 0):.2f} | "
              f"Summary: {data.get('summary', '')[:80]}...")

        return {
            'platform': 'Google via Gemini Search',
            'posts_analyzed': total,
            'bullish_count': data.get('bullish_count', 0),
            'bearish_count': data.get('bearish_count', 0),
            'neutral_count': data.get('neutral_count', 0),
            'sentiment_score': data.get('sentiment_score', 0.0),
            'top_posts': data.get('headlines', []),
            'top_geopolitical_events': data.get('top_geopolitical_events', []),
            'summary': data.get('summary', '')
        }

    except json.JSONDecodeError as e:
        print(f"Error parsing Gemini search response as JSON: {e}")
        print(f"Raw response: {response.text[:200]}")
        return {
            'platform': 'Google via Gemini Search',
            'posts_analyzed': 0,
            'sentiment_score': 0,
            'top_posts': [],
            'top_geopolitical_events': [],
            'summary': 'JSON parse error'
        }
    except Exception as e:
        print(f"Error fetching Gemini search sentiment: {e}")
        return {
            'platform': 'Google via Gemini Search',
            'posts_analyzed': 0,
            'sentiment_score': 0,
            'top_posts': [],
            'top_geopolitical_events': [],
            'summary': f"Error: {e}"
        }