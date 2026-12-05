import streamlit as st

st.set_page_config(page_title="Portfolio Risk Engine", layout="wide")

st.title("Portfolio Risk Engine")
st.write("Trading journal and risk analytics for a demo trading account.")
st.markdown(
    """
- **New Trade**: record a trade
- **Trade Log**: see all trades
"""
)