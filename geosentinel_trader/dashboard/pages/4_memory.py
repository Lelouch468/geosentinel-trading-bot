import streamlit as st
from memory.vector_store import get_memory_stats

st.title("ChromaDB Vector Memory")

stats = get_memory_stats()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Records", stats.get('total_records', 0))
with col2:
    st.metric("Historical Records", stats.get('total_historical_records', 0))
with col3:
    st.metric("Live Trade Records", stats.get('total_trade_records', 0))

st.subheader("Memory Insights")
st.write("The AI uses this memory to recall similar past market conditions and learn from previous trades.")
st.write(f"**Historical Win Rate:** {stats.get('historical_win_rate', 0.0):.2f}%")
st.write(f"**Average PnL:** {stats.get('avg_pnl', 0.0):.2f}%")

st.info("To wipe and reload memory, please use the Setup Wizard.")
