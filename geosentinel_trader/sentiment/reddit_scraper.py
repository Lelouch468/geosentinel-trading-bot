import praw
from config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT

BULLISH_KEYWORDS = ["bullish", "moon", "buy", "adoption", "approved", "positive", "surge", "rally"]
BEARISH_KEYWORDS = ["crash", "ban", "sell", "fear", "dump", "hack", "regulation", "warning", "collapse"]

def fetch_reddit_sentiment(query: str, subreddits: list, limit: int = 20) -> dict:
    """Fetches sentiment from Reddit."""
    try:
        reddit = praw.Reddit(
            client_id=REDDIT_CLIENT_ID,
            client_secret=REDDIT_CLIENT_SECRET,
            user_agent=REDDIT_USER_AGENT
        )
        
        bullish_count = 0
        bearish_count = 0
        neutral_count = 0
        top_posts = []
        
        for sub in subreddits:
            subreddit = reddit.subreddit(sub)
            for submission in subreddit.search(query, sort='new', limit=limit):
                text = (submission.title + " " + submission.selftext).lower()
                
                is_bullish = any(word in text for word in BULLISH_KEYWORDS)
                is_bearish = any(word in text for word in BEARISH_KEYWORDS)
                
                if is_bullish and not is_bearish:
                    bullish_count += 1
                elif is_bearish and not is_bullish:
                    bearish_count += 1
                else:
                    neutral_count += 1
                    
                top_posts.append({
                    'title': submission.title,
                    'score': submission.score,
                    'url': submission.url
                })

        total = bullish_count + bearish_count + neutral_count
        sentiment_score = 0
        if total > 0:
            sentiment_score = (bullish_count - bearish_count) / total
            
        return {
            'platform': 'Reddit',
            'posts_analyzed': total,
            'bullish_count': bullish_count,
            'bearish_count': bearish_count,
            'neutral_count': neutral_count,
            'sentiment_score': sentiment_score,
            'top_posts': sorted(top_posts, key=lambda x: x['score'], reverse=True)[:5],
            'summary': f"Analyzed {total} posts across {len(subreddits)} subreddits."
        }
    except Exception as e:
        print(f"Error fetching Reddit sentiment: {e}")
        return {
            'platform': 'Reddit',
            'posts_analyzed': 0,
            'sentiment_score': 0,
            'top_posts': [],
            'summary': f"Error: {e}"
        }
