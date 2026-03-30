import streamlit as st
import pandas as pd
import os
import glob
from backtester.engine import run_backtest

st.title("Backtesting Engine")

data_dir = os.path.join("data", "historical")
csv_files = glob.glob(os.path.join(data_dir, "*.csv"))

if not csv_files:
    st.warning("No historical data found. Please run the Setup Wizard.")
else:
    selected_file = st.selectbox("Select Data for Backtest", [os.path.basename(f) for f in csv_files])
    initial_balance = st.number_input("Initial Balance (USDT)", min_value=100.0, value=10000.0)
    
    if st.button("Run Backtest"):
        with st.spinner("Running backtest simulation..."):
            file_path = os.path.join(data_dir, selected_file)
            df = pd.read_csv(file_path)
            
            results = run_backtest(df, initial_balance)
            
            if 'error' in results:
                st.error(results['error'])
            else:
                st.success("Backtest Complete!")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Final Balance", f"${results['final_balance']:.2f}", f"{results['total_pnl_pct']:.2f}%")
                with col2:
                    st.metric("Total Trades", results['total_trades'])
                with col3:
                    st.metric("Win Rate", f"{results['win_rate']:.2f}%")
                    
                st.subheader("Trade History")
                if results['trade_history']:
                    st.dataframe(pd.DataFrame(results['trade_history']))
                else:
                    st.info("No trades executed during backtest.")
