import streamlit as st

from engine.trades import get_trades

st.title("Trade Log")

df = get_trades()

if df.empty:
    st.info("No trades yet. Add one from the New Trade page.")
else:
    df["status"] = df["exit_price"].isna().map({True: "OPEN", False: "CLOSED"})
    columns = ["id", "status", "ticker", "side", "quantity", "entry_price", "entry_time",
               "exit_price", "exit_time", "fees", "stop_loss", "strategy", "notes"]
    st.dataframe(df[columns], hide_index=True)
    st.caption(f"{len(df)} trades, {(df['status'] == 'OPEN').sum()} open")