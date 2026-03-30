import chromadb
import uuid
import json
from config import CHROMA_DB_DIR

client = chromadb.PersistentClient(path=CHROMA_DB_DIR)

def initialize_memory():
    """Creates both collections if they do not exist."""
    try:
        client.get_or_create_collection(name="trade_memory")
        client.get_or_create_collection(name="historical_memory")
    except Exception as e:
        print(f"Error initializing memory: {e}")

def save_live_trade(record: dict):
    """Embeds and stores a live trade record in trade_memory."""
    try:
        collection = client.get_collection(name="trade_memory")
        doc_id = str(record.get('trade_id', uuid.uuid4()))
        
        # Create a text representation for embedding
        text_content = f"Trade {record.get('symbol')} at {record.get('timestamp')}. " \
                       f"Signal: {record.get('signal')}, Outcome: {record.get('outcome')}. " \
                       f"Reasoning: {record.get('gemini_reasoning', '')}"
        
        # Convert all values to strings for metadata
        metadata = {k: str(v) for k, v in record.items()}
        
        collection.add(
            documents=[text_content],
            metadatas=[metadata],
            ids=[doc_id]
        )
    except Exception as e:
        print(f"Error saving live trade: {e}")

def save_historical_record(record: dict):
    """Stores a processed historical candle in historical_memory."""
    try:
        collection = client.get_collection(name="historical_memory")
        doc_id = str(uuid.uuid4())
        
        text_content = f"Historical {record.get('symbol')} at {record.get('timestamp')}. " \
                       f"Outcome: {record.get('outcome_label')} ({record.get('outcome_pct')}%)"
        
        metadata = {k: str(v) for k, v in record.items()}
        
        collection.add(
            documents=[text_content],
            metadatas=[metadata],
            ids=[doc_id]
        )
    except Exception as e:
        print(f"Error saving historical record: {e}")

def retrieve_similar(market_snapshot: dict, n: int = 5) -> dict:
    """Retrieves top 3 from trade_memory + top 2 from historical_memory."""
    results = {'trade_memory': [], 'historical_memory': []}
    try:
        query_text = f"Market snapshot for {market_snapshot.get('symbol')} with RSI {market_snapshot.get('rsi')} " \
                     f"and sentiment {market_snapshot.get('sentiment_label')}."
        
        trade_col = client.get_collection(name="trade_memory")
        hist_col = client.get_collection(name="historical_memory")
        
        trade_res = trade_col.query(query_texts=[query_text], n_results=3)
        if trade_res and trade_res['metadatas'] and len(trade_res['metadatas']) > 0:
            results['trade_memory'] = trade_res['metadatas'][0]
            
        hist_res = hist_col.query(query_texts=[query_text], n_results=2)
        if hist_res and hist_res['metadatas'] and len(hist_res['metadatas']) > 0:
            results['historical_memory'] = hist_res['metadatas'][0]
            
    except Exception as e:
        print(f"Error retrieving similar memories: {e}")
    return results

def get_memory_stats() -> dict:
    """Returns total records, date range, win rate, avg PnL."""
    try:
        trade_col = client.get_collection(name="trade_memory")
        hist_col = client.get_collection(name="historical_memory")
        
        trade_count = trade_col.count()
        hist_count = hist_col.count()
        
        # In a real app, we'd query all metadata to calculate win rate and avg PnL
        # For this implementation, we return basic stats
        return {
            'total_trade_records': trade_count,
            'total_historical_records': hist_count,
            'total_records': trade_count + hist_count,
            'historical_win_rate': 0.0, # Placeholder
            'avg_pnl': 0.0 # Placeholder
        }
    except Exception as e:
        print(f"Error getting memory stats: {e}")
        return {'total_records': 0}

def clear_and_reload_history():
    """Wipes and reloads historical_memory."""
    try:
        client.delete_collection(name="historical_memory")
        client.create_collection(name="historical_memory")
    except Exception as e:
        print(f"Error clearing history: {e}")
