import streamlit as st
import pandas as pd
import json
import os
from config import PORTFOLIO_FILE, SIGNALS_LOG_FILE

st.title("Live Trading Dashboard")

# Load Portfolio
if os.path.exists(PORTFOLIO_FILE):
    with open(PORTFOLIO_FILE, 'r') as f:
        portfolio = json.load(f)
else:
    portfolio = {'usdt_balance': 0, 'positions': [], 'total_pnl_pct': 0, 'daily_pnl_pct': 0}

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("USDT Balance", f"${portfolio.get('usdt_balance', 0):.2f}")
with col2:
    st.metric("Total PnL", f"{portfolio.get('total_pnl_pct', 0):.2f}%")
with col3:
    st.metric("Open Positions", len(portfolio.get('positions', [])))

st.subheader("Open Positions")
if portfolio.get('positions'):
    df_pos = pd.DataFrame(portfolio['positions'])
    st.dataframe(df_pos)
else:
    st.info("No open positions.")

st.subheader("Recent Signals")
if os.path.exists(SIGNALS_LOG_FILE):
    signals = []
    with open(SIGNALS_LOG_FILE, 'r') as f:
        for line in f.readlines()[-10:]:
            try:
                signals.append(json.loads(line))
            except:
                pass
    if signals:
        df_sig = pd.DataFrame(signals)
        st.dataframe(df_sig[['signal', 'confidence', 'primary_driver', 'risk_level', 'reasoning']])
    else:
        st.info("No recent signals.")
else:
    st.info("No signals logged yet.")
