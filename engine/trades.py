import pandas as pd
from engine.db import get_connection

NUMERIC_COLUMNS = ["quantity", "entry_price", "exit_price", "fees", "stop_loss"]
TIME_COLUMNS = ["entry_time", "exit_time", "created_at"]
LOCAL_TZ = "Europe/Athens"


def add_trade(ticker, side, quantity, entry_price, entry_time,
              exit_price=None, exit_time=None, fees=0,
              stop_loss=None, strategy=None, notes=None):
    """Αποθηκεύει μία συναλλαγή και επιστρέφει το id της."""
    sql = """
        INSERT INTO trades (ticker, side, quantity, entry_price, entry_time,
                            exit_price, exit_time, fees, stop_loss, strategy, notes)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id;
    """
    params = (ticker.strip().upper(), side, quantity, entry_price, entry_time,
              exit_price, exit_time, fees, stop_loss, strategy, notes)

    conn = get_connection()
    try:
        with conn:                      # commit αν πετύχει, rollback αν σκάσει
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchone()[0]
    finally:
        conn.close()


def get_trades():
    """Επιστρέφει όλες τις συναλλαγές σε DataFrame, με χρονολογική σειρά."""
    sql = "SELECT * FROM trades ORDER BY entry_time;"

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
            columns = [col[0] for col in cur.description]
    finally:
        conn.close()

    df = pd.DataFrame(rows, columns=columns)
    df[NUMERIC_COLUMNS] = df[NUMERIC_COLUMNS].astype(float)
    for col in TIME_COLUMNS:
        df[col] = pd.to_datetime(df[col], utc=True).dt.tz_convert(LOCAL_TZ)
    return df



def delete_trade(trade_id):
    """Σβήνει μία συναλλαγή. Επιστρέφει 1 αν σβήστηκε, 0 αν δεν βρέθηκε."""
    sql = "DELETE FROM trades WHERE id = %s;"

    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql, (int(trade_id),))
                return cur.rowcount
    finally:
        conn.close()