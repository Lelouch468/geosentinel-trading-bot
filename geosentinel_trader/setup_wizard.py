import streamlit as st
import pandas as pd
import os
from data.collector import download_binance_history
from data.indicators import process_historical_data
from memory.historical_loader import bulk_load_history_to_memory
from config import DEFAULT_SYMBOLS, DEFAULT_TIMEFRAMES

def run_setup_wizard():
    """Runs the initial setup wizard to populate historical memory."""
    st.title("GeoSentinel Setup Wizard")
    st.write("Welcome to GeoSentinel! Let's initialize your AI's memory with historical data.")
    
    source = st.radio("Choose Data Source:", ("Binance Auto-Download (Free)", "CSV Upload"))
    
    if source == "Binance Auto-Download (Free)":
        st.write("This will download historical data directly from Binance.")
        years_back = st.slider("Years of History to Download", min_value=1, max_value=5, value=3)
        
        if st.button("Start Download & Processing"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            total_tasks = len(DEFAULT_SYMBOLS) * len(DEFAULT_TIMEFRAMES)
            task_num = 0
            
            all_processed_data = []
            
            # Calculate start date based on selected years
            import datetime
            start_year = datetime.datetime.now().year - years_back
            start_date = f"{start_year}-01-01"
            
            for symbol in DEFAULT_SYMBOLS:
                for tf in DEFAULT_TIMEFRAMES:
                    status_text.text(f"Downloading {symbol} ({tf}) since {start_date}...")
                    df = download_binance_history(symbol, tf, start_date) 
                    
                    if not df.empty:
                        status_text.text(f"Processing {symbol} ({tf})...")
                        processed_df = process_historical_data(df)
                        processed_df['symbol'] = symbol
                        processed_df['timeframe'] = tf
                        all_processed_data.append(processed_df)
                        
                    task_num += 1
                    progress_bar.progress(task_num / total_tasks)
                    
            if all_processed_data:
                status_text.text("Loading data into ChromaDB Memory...")
                combined_df = pd.concat(all_processed_data, ignore_index=True)
                bulk_load_history_to_memory(combined_df, batch_size=500)
                status_text.text(f"Setup Complete! Loaded {len(combined_df)} records.")
                st.success("Your AI now has historical experience. You can proceed to the dashboard.")
            else:
                st.error("Failed to download data.")
                
    else:
        uploaded_file = st.file_uploader("Upload CSV (timestamp, open, high, low, close, volume)", type="csv")
        if uploaded_file is not None:
            if st.button("Process & Load CSV"):
                df = pd.read_csv(uploaded_file)
                st.write("Processing data...")
                processed_df = process_historical_data(df)
                processed_df['symbol'] = 'CUSTOM'
                processed_df['timeframe'] = 'CUSTOM'
                
                st.write("Loading into memory...")
                bulk_load_history_to_memory(processed_df, batch_size=500)
                st.success(f"Setup Complete! Loaded {len(processed_df)} records.")

if __name__ == "__main__":
    run_setup_wizard()
