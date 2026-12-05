"""
Fill the database with realistic SAMPLE trades, for development and demos.

Run from the project root:
    python -m scripts.seed_sample_data          # add sample trades
    python -m scripts.seed_sample_data --reset  # delete old sample trades first

Every sample trade has notes = '[sample]', so it can be removed later
without touching real trades.
"""
import argparse
import datetime as dt
import random

from engine.db import get_connection
from engine.trades import add_trade

SAMPLE_TAG = "[sample]"
N_CLOSED = 30
N_OPEN = 3
STOP_PCT = 0.03          # stop loss 3% away from entry
FEES = 2.00              # commission per trade (entry + exit)

# Rough price levels, so the numbers look realistic
BASE_PRICES = {
    "AAPL": 230, "MSFT": 420, "NVDA": 140, "AMZN": 200,
    "GOOGL": 170, "META": 580, "TSLA": 250, "JPM": 220,
}
STRATEGIES = ["breakout", "pullback", "earnings"]


def count_samples():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM trades WHERE notes = %s;", (SAMPLE_TAG,))
            return cur.fetchone()[0]
    finally:
        conn.close()


def delete_samples():
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM trades WHERE notes = %s;", (SAMPLE_TAG,))
                return cur.rowcount
    finally:
        conn.close()


def random_weekday(start, end):
    """A random Monday-Friday date between start and end."""
    while True:
        day = start + dt.timedelta(days=random.randint(0, (end - start).days))
        if day.weekday() < 5:
            return day


def make_trade(entry_day, is_open=False):
    ticker = random.choice(list(BASE_PRICES))
    side = random.choice(["LONG", "LONG", "SHORT"])          # 2 out of 3 are LONG
    entry_price = round(BASE_PRICES[ticker] * random.uniform(0.95, 1.05), 2)
    quantity = max(1, round(2000 / entry_price))            # about 2,000 per position
    direction = 1 if side == "LONG" else -1
    stop_loss = round(entry_price * (1 - direction * STOP_PCT), 2)
    entry_time = dt.datetime.combine(entry_day, dt.time(16, 30))

    trade = dict(
        ticker=ticker, side=side, quantity=quantity,
        entry_price=entry_price, entry_time=entry_time,
        fees=FEES / 2 if is_open else FEES,                 # only entry fee so far
        stop_loss=stop_loss, strategy=random.choice(STRATEGIES), notes=SAMPLE_TAG,
    )
    if is_open:
        return trade

    # Return of the trade in the trader's direction: small positive edge, real noise
    r = random.gauss(0.004, 0.03)
    r = max(r, -STOP_PCT)                                    # the stop caps the loss
    exit_price = round(entry_price * (1 + direction * r), 2)
    exit_day = entry_day + dt.timedelta(days=random.randint(1, 10))
    while exit_day.weekday() >= 5:                           # markets are closed at weekends
        exit_day += dt.timedelta(days=1)

    trade.update(exit_price=exit_price,
                 exit_time=dt.datetime.combine(exit_day, dt.time(21, 30)))
    return trade


def main():
    parser = argparse.ArgumentParser(description="Insert sample trades.")
    parser.add_argument("--reset", action="store_true", help="delete old sample trades first")
    args = parser.parse_args()

    if args.reset:
        print(f"Deleted {delete_samples()} old sample trades.")
    elif count_samples() > 0:
        print("Sample trades already exist. Use --reset to replace them.")
        return

    random.seed(42)                                          # same data on every run

    closed_days = sorted(random_weekday(dt.date(2026, 9, 1), dt.date(2026, 11, 20))
                         for _ in range(N_CLOSED))
    open_days = sorted(random_weekday(dt.date(2026, 11, 24), dt.date(2026, 12, 4))
                       for _ in range(N_OPEN))

    for day in closed_days:
        add_trade(**make_trade(day))
    for day in open_days:
        add_trade(**make_trade(day, is_open=True))

    print(f"Inserted {N_CLOSED} closed and {N_OPEN} open sample trades.")


if __name__ == "__main__":
    main()