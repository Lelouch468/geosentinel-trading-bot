import tweepy
from config import TWITTER_BEARER_TOKEN

BULLISH_KEYWORDS = ["bullish", "moon", "buy", "adoption", "approved", "positive", "surge", "rally"]
BEARISH_KEYWORDS = ["crash", "ban", "sell", "fear", "dump", "hack", "regulation", "warning", "collapse"]

def fetch_twitter_sentiment(query: str, max_results: int = 50) -> dict:
    """Fetches sentiment from X/Twitter."""
    try:
        client = tweepy.Client(bearer_token=TWITTER_BEARER_TOKEN)
        response = client.search_recent_tweets(
            query=query, 
            max_results=max_results, 
            tweet_fields=['public_metrics', 'created_at']
        )
        
        if not response.data:
            return {'platform': 'Twitter', 'posts_analyzed': 0, 'sentiment_score': 0, 'top_posts': [], 'summary': "No tweets found."}

        bullish_count = 0
        bearish_count = 0
        neutral_count = 0
        top_posts = []
        
        for tweet in response.data:
            text = tweet.text.lower()
            metrics = tweet.public_metrics
            engagement = metrics['retweet_count'] + metrics['like_count'] + 1 # +1 to avoid zero division
            
            is_bullish = any(word in text for word in BULLISH_KEYWORDS)
            is_bearish = any(word in text for word in BEARISH_KEYWORDS)
            
            if is_bullish and not is_bearish:
                bullish_count += engagement
            elif is_bearish and not is_bullish:
                bearish_count += engagement
            else:
                neutral_count += engagement
                
            top_posts.append({
                'text': tweet.text,
                'engagement': engagement,
                'created_at': tweet.created_at
            })

        total = bullish_count + bearish_count + neutral_count
        sentiment_score = 0
        if total > 0:
            sentiment_score = (bullish_count - bearish_count) / total
            
        return {
            'platform': 'Twitter',
            'posts_analyzed': len(response.data),
            'bullish_count': bullish_count,
            'bearish_count': bearish_count,
            'neutral_count': neutral_count,
            'sentiment_score': sentiment_score,
            'top_posts': sorted(top_posts, key=lambda x: x['engagement'], reverse=True)[:5],
            'summary': f"Analyzed {len(response.data)} tweets."
        }
    except Exception as e:
        print(f"Error fetching Twitter sentiment: {e}")
        return {
            'platform': 'Twitter',
            'posts_analyzed': 0,
            'sentiment_score': 0,
            'top_posts': [],
            'summary': f"Error: {e}"
        }
