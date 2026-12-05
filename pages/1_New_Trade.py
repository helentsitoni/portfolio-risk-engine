import datetime as dt

import streamlit as st

from engine.trades import add_trade

st.set_page_config(page_title="New Trade", layout="wide")
st.title("New Trade")

# A new form_id gives a fresh, empty form after a successful save
if "form_id" not in st.session_state:
    st.session_state.form_id = 0
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

# Outside the form, so the exit fields appear/disappear immediately
is_closed = st.checkbox("Trade is closed", value=True)

with st.form(f"new_trade_{st.session_state.form_id}"):
    c1, c2, c3 = st.columns(3)
    ticker = c1.text_input("Ticker", placeholder="AAPL")
    side = c2.selectbox("Side", ["LONG", "SHORT"])
    quantity = c3.number_input("Quantity", min_value=0.0001, value=1.0, format="%.4f")

    c1, c2, c3 = st.columns(3)
    entry_price = c1.number_input("Entry price", min_value=0.0001, value=None, format="%.4f")
    entry_date = c2.date_input("Entry date", value=dt.date.today())
    entry_clock = c3.time_input("Entry time", value=dt.time(16, 30))

    exit_price = exit_date = exit_clock = None
    if is_closed:
        c1, c2, c3 = st.columns(3)
        exit_price = c1.number_input("Exit price", min_value=0.0001, value=None, format="%.4f")
        exit_date = c2.date_input("Exit date", value=dt.date.today())
        exit_clock = c3.time_input("Exit time", value=dt.time(22, 0))

    c1, c2 = st.columns(2)
    fees = c1.number_input("Fees", min_value=0.0, value=0.0, format="%.2f")
    stop_loss = c2.number_input("Stop loss (optional)", min_value=0.0001, value=None, format="%.4f")

    strategy = st.text_input("Strategy (optional)", placeholder="breakout")
    notes = st.text_area("Notes (optional)")

    submitted = st.form_submit_button("Save trade")

if submitted:
    entry_time = dt.datetime.combine(entry_date, entry_clock)
    exit_time = dt.datetime.combine(exit_date, exit_clock) if is_closed else None

    # Friendly checks before we hit the database
    errors = []
    if not ticker.strip():
        errors.append("Ticker is required.")
    if entry_price is None:
        errors.append("Entry price is required.")
    if is_closed and exit_price is None:
        errors.append("Exit price is required for a closed trade.")
    if is_closed and exit_time < entry_time:
        errors.append("Exit time cannot be before entry time.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        try:
            trade_id = add_trade(
                ticker=ticker,
                side=side,
                quantity=quantity,
                entry_price=entry_price,
                entry_time=entry_time,
                exit_price=exit_price,
                exit_time=exit_time,
                fees=fees,
                stop_loss=stop_loss,
                strategy=strategy.strip() or None,
                notes=notes.strip() or None,
            )
            st.session_state.flash = f"Saved trade #{trade_id}: {side} {quantity:g} {ticker.strip().upper()}"
            st.session_state.form_id += 1
            st.rerun()
        except Exception as exc:
            st.error(f"Could not save the trade: {exc}")