import streamlit as st
from sentiment.aggregator import aggregate_sentiment

st.title("Geopolitical Sentiment Engine")

if st.button("Refresh Sentiment Analysis"):
    with st.spinner("Analyzing Reddit, Twitter, and Google News..."):
        sentiment = aggregate_sentiment("crypto regulation", "bitcoin", "crypto news")
        
        st.success("Analysis Complete!")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Overall Score", f"{sentiment['overall_score']:.2f}")
        with col2:
            st.metric("Sentiment Label", sentiment['label'])
        with col3:
            st.metric("Confidence", f"{sentiment['confidence']:.2f}")
            
        st.subheader("Source Breakdown")
        st.write(f"**Reddit:** {sentiment['source_scores']['reddit']:.2f}")
        st.write(f"**Twitter/X:** {sentiment['source_scores']['twitter']:.2f}")
        st.write(f"**Google News:** {sentiment['source_scores']['google']:.2f}")
        
        st.subheader("Top Geopolitical Events")
        for event in sentiment['top_geopolitical_events']:
            st.write(f"- {event}")
