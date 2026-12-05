import streamlit as st

from engine.trades import delete_trade, get_trades

st.set_page_config(page_title="Trade Log", layout="wide")
st.title("Trade Log")

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

df = get_trades()

if df.empty:
    st.info("No trades yet. Add one from the New Trade page.")
    st.stop()

df["status"] = df["exit_price"].isna().map({True: "OPEN", False: "CLOSED"})
columns = ["id", "status", "ticker", "side", "quantity", "entry_price", "entry_time",
           "exit_price", "exit_time", "fees", "stop_loss", "strategy", "notes"]
st.dataframe(df[columns], hide_index=True)

n_open = (df["status"] == "OPEN").sum()
st.caption(f"{len(df)} trade(s), {n_open} open")

# ---- Delete a trade ----
st.subheader("Delete a trade")

labels = {
    row.id: f"#{row.id}  {row.ticker} {row.side} {row.quantity:g} @ {row.entry_price:g}  ({row.entry_time:%Y-%m-%d})"
    for row in df.itertuples()
}
c1, c2, c3 = st.columns([3, 1, 1])
to_delete = c1.selectbox("Trade", list(labels), format_func=labels.get)
sure = c2.checkbox("I'm sure")
if c3.button("Delete", type="primary", disabled=not sure):
    delete_trade(to_delete)
    st.session_state.flash = f"Deleted {labels[to_delete]}"
    st.rerun()