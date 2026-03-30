import pandas as pd
import uuid
import datetime
from memory.vector_store import clear_and_reload_history, client
from data.collector import (
    fetch_fear_greed_history, 
    fetch_google_trends_history, 
    fetch_cryptopanic_history, 
    fetch_fear_greed
)
from config import CRYPTOPANIC_API_KEY

def bulk_load_history_to_memory(processed_df: pd.DataFrame, batch_size: int = 100):
    """Loads processed historical data into ChromaDB in batches, enriched with sentiment."""
    if processed_df.empty:
        print("No data to load.")
        return
        
    clear_and_reload_history()
    collection = client.get_or_create_collection(name="historical_memory")
    
    total_records = len(processed_df)
    print(f"Loading {total_records} records into historical memory...")
    
    # Step 1 - Pre-fetch all sentiment data ONCE
    print("Pre-fetching historical sentiment data...")
    fg_history = fetch_fear_greed_history(limit=1000)
    trends_history = fetch_google_trends_history()
    print(f"Fear & Greed data: {len(fg_history)} days loaded")
    print(f"Google Trends data: {len(trends_history)} days loaded")
    
    records = processed_df.to_dict('records')
    news_cache = {}
    
    fg_count = 0
    news_count = 0
    
    documents = []
    metadatas = []
    ids = []
    
    # Step 2 - Loop through each candle record and enrich it
    for i, record in enumerate(records):
        if 'timestamp' in record:
            record['timestamp'] = str(record['timestamp'])
            
        date_key = record['timestamp'][:10]
        
        # Add Fear & Greed data
        fg_data = fg_history.get(date_key, {})
        record['fear_greed_value'] = fg_data.get('value', 50)
        record['fear_greed_label'] = fg_data.get('classification', 'Neutral')
        if fg_data:
            fg_count += 1
            
        # Add Google Trends data
        record['google_trends_score'] = trends_history.get(date_key, 50)
        
        # Add CryptoPanic news
        if date_key not in news_cache:
            news_cache[date_key] = fetch_cryptopanic_history(date_key, CRYPTOPANIC_API_KEY)
        
        news_data = news_cache[date_key]
        record['top_headlines'] = str(news_data.get('headlines', []))
        record['news_sentiment_score'] = news_data.get('sentiment_score', 0)
        record['news_article_count'] = news_data.get('article_count', 0)
        
        if news_data.get('article_count', 0) > 0:
            news_count += 1
            
        # Step 3 - Save enriched record to ChromaDB
        text_content = (
            f"Historical {record.get('symbol')} at {record.get('timestamp')}. "
            f"Price outcome: {record.get('outcome_label')} ({record.get('outcome_pct', 0):.2f}%). "
            f"Fear & Greed: {record.get('fear_greed_value')} ({record.get('fear_greed_label')}). "
            f"Google Trends: {record.get('google_trends_score')}. "
            f"News sentiment: {record.get('news_sentiment_score', 0):.2f}. "
            f"Headlines: {record.get('top_headlines', 'None')}."
        )
        
        metadata = {k: str(v) for k, v in record.items()}
        
        documents.append(text_content)
        metadatas.append(metadata)
        ids.append(str(uuid.uuid4()))
        
        # Step 4 - Progress reporting
        if (i + 1) % batch_size == 0 or (i + 1) == total_records:
            print(f"Progress: {i + 1}/{total_records} records | Date: {date_key} | F&G: {record['fear_greed_value']} | Trends: {record['google_trends_score']}")
            
            try:
                collection.add(documents=documents, metadatas=metadatas, ids=ids)
            except Exception as e:
                print(f"Error saving batch to ChromaDB: {e}")
                
            documents = []
            metadatas = []
            ids = []

    # Step 5 - Final summary
    if records:
        start_date = records[0]['timestamp'][:10]
        end_date = records[-1]['timestamp'][:10]
        print(f"\n--- Bulk Load Summary ---")
        print(f"Total records loaded: {total_records}")
        print(f"Date range: {start_date} to {end_date}")
        print(f"Records with Fear & Greed data: {fg_count}")
        print(f"Records with CryptoPanic news: {news_count}")
        print("Bulk loading complete.")

def get_enriched_market_snapshot(market_data: dict) -> dict:
    """Enriches a LIVE market snapshot with today's sentiment."""
    try:
        # Fetch today's Fear & Greed
        fg_data = fetch_fear_greed()
        market_data['fear_greed_value'] = fg_data.get('value', 50)
        market_data['fear_greed_label'] = fg_data.get('classification', 'Neutral')
        
        # Fetch today's Google Trends
        today_str = datetime.datetime.now().strftime('%Y-%m-%d')
        trends = fetch_google_trends_history()
        market_data['google_trends_score'] = trends.get(today_str, 50)
            
        # Fetch today's CryptoPanic news
        news_data = fetch_cryptopanic_history(today_str, CRYPTOPANIC_API_KEY)
        market_data['top_headlines'] = str(news_data.get('headlines', []))
        market_data['news_sentiment_score'] = news_data.get('sentiment_score', 0)
        market_data['news_article_count'] = news_data.get('article_count', 0)
        
    except Exception as e:
        print(f"Warning: Failed to enrich market snapshot: {e}")
        
    return market_data
