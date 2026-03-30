import streamlit as st
import pandas as pd
import os
import glob

st.title("Historical Data Viewer")

data_dir = os.path.join("data", "historical")
csv_files = glob.glob(os.path.join(data_dir, "*.csv"))

if not csv_files:
    st.warning("No historical data found. Please run the Setup Wizard.")
else:
    selected_file = st.selectbox("Select Historical Data File", [os.path.basename(f) for f in csv_files])
    
    if selected_file:
        file_path = os.path.join(data_dir, selected_file)
        df = pd.read_csv(file_path)
        
        st.write(f"Loaded {len(df)} rows.")
        st.dataframe(df.head(100))
        
        st.subheader("Price Chart (Close)")
        st.line_chart(df['close'])
