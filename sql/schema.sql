-- Portfolio Risk Engine: trades table
-- One row = one trade (open -> close). An open trade has exit_price / exit_time = NULL.

CREATE TABLE IF NOT EXISTS trades (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    ticker       VARCHAR(15)   NOT NULL,                 -- yfinance symbol, e.g. AAPL, ALPHA.AT
    side         VARCHAR(5)    NOT NULL,                 -- LONG or SHORT
    quantity     NUMERIC(14,4) NOT NULL,                 -- always positive; direction comes from side

    entry_price  NUMERIC(14,4) NOT NULL,
    entry_time   TIMESTAMPTZ   NOT NULL,

    exit_price   NUMERIC(14,4),                          -- NULL while the trade is open
    exit_time    TIMESTAMPTZ,

    fees         NUMERIC(10,2) NOT NULL DEFAULT 0,       -- commissions for entry + exit
    stop_loss    NUMERIC(14,4),                          -- planned stop (optional)
    strategy     VARCHAR(50),                            -- setup name, e.g. 'breakout'
    notes        TEXT,                                   -- why I entered / what I learned

    created_at   TIMESTAMPTZ   NOT NULL DEFAULT now(),   -- when the row was recorded

    CONSTRAINT chk_side       CHECK (side IN ('LONG', 'SHORT')),
    CONSTRAINT chk_ticker     CHECK (ticker = UPPER(ticker)),
    CONSTRAINT chk_quantity   CHECK (quantity > 0),
    CONSTRAINT chk_entry      CHECK (entry_price > 0),
    CONSTRAINT chk_exit_price CHECK (exit_price IS NULL OR exit_price > 0),
    CONSTRAINT chk_fees       CHECK (fees >= 0),
    CONSTRAINT chk_exit_pair  CHECK ((exit_price IS NULL) = (exit_time IS NULL)),
    CONSTRAINT chk_exit_after CHECK (exit_time IS NULL OR exit_time >= entry_time)
);