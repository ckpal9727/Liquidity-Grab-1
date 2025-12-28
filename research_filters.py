import pandas as pd
import itertools

# ===============================
# CONFIG
# ===============================
INITIAL_CAPITAL = 10_000
RISK_PCT = 0.01
RR = 2.0
LOOKBACK = 3

EMA_LIST = [20, 50, 100, 200]
USE_SESSION = [False, True]
USE_VOL_FILTER = [False, True]

# ===============================
# LOAD DATA
# ===============================
df_1h = pd.read_csv("data/BTCUSD_1h.csv", parse_dates=["timestamp"])
df_15m = pd.read_csv("data/BTCUSD_15m.csv", parse_dates=["timestamp"])

df_1h.set_index("timestamp", inplace=True)
df_15m.set_index("timestamp", inplace=True)

# ===============================
# BASE FEATURES (ONCE)
# ===============================
df_1h["prev_high"] = df_1h["high"].shift(1).rolling(LOOKBACK).max()
df_1h["prev_low"] = df_1h["low"].shift(1).rolling(LOOKBACK).min()

df_1h["sweep_up"] = (df_1h["high"] > df_1h["prev_high"]) & (df_1h["close"] < df_1h["prev_high"])
df_1h["sweep_down"] = (df_1h["low"] < df_1h["prev_low"]) & (df_1h["close"] > df_1h["prev_low"])

# Volatility
df_1h["atr"] = (df_1h["high"] - df_1h["low"]).rolling(14).mean()
df_1h["atr_ok"] = df_1h["atr"] > df_1h["atr"].rolling(50).median()

# ===============================
# SESSION FILTER
# ===============================
def in_session(ts):
    hour = ts.hour
    return (7 <= hour <= 11) or (13 <= hour <= 17)  # London + NY

# ===============================
# BACKTEST FUNCTION
# ===============================
def run_backtest(ema_len, use_session, use_vol):

    df = df_15m.copy()
    h1 = df_1h.copy()

    # Trend
    h1["ema"] = h1["close"].ewm(span=ema_len, adjust=False).mean()
    h1["trend"] = h1["close"] > h1["ema"]

    df["hour"] = df.index.floor("1H")
    df["is_first"] = df.index.minute == 0

    df["trend"] = df["hour"].map(h1["trend"])
    df["sweep_up"] = df["hour"].map(h1["sweep_up"]).fillna(False)
    df["sweep_down"] = df["hour"].map(h1["sweep_down"]).fillna(False)
    df["vol_ok"] = df["hour"].map(h1["atr_ok"]).fillna(True)

    capital = INITIAL_CAPITAL
    risk_amt = INITIAL_CAPITAL * RISK_PCT
    trades = []
    in_trade = False

    for i in range(1, len(df)):
        row = df.iloc[i]
        prev = df.iloc[i - 1]

        if not in_trade and row["is_first"]:

            if use_session and not in_session(row.name):
                continue

            if use_vol and not row["vol_ok"]:
                continue

            # LONG
            if row["sweep_down"] and row["trend"]:
                risk = row["open"] - prev["low"]
                if risk > 0:
                    tp = row["open"] + RR * risk
                    sl = prev["low"]
                    direction = "long"
                    in_trade = True

            # SHORT
            elif row["sweep_up"] and not row["trend"]:
                risk = prev["high"] - row["open"]
                if risk > 0:
                    tp = row["open"] - RR * risk
                    sl = prev["high"]
                    direction = "short"
                    in_trade = True

        if in_trade:
            if direction == "long":
                if row["low"] <= sl:
                    trades.append(-risk_amt)
                    in_trade = False
                elif row["high"] >= tp:
                    trades.append(risk_amt * RR)
                    in_trade = False
            else:
                if row["high"] >= sl:
                    trades.append(-risk_amt)
                    in_trade = False
                elif row["low"] <= tp:
                    trades.append(risk_amt * RR)
                    in_trade = False

    if not trades:
        return None

    trades = pd.Series(trades)
    wins = trades[trades > 0]
    losses = trades[trades < 0]

    return {
        "ema": ema_len,
        "session": use_session,
        "vol": use_vol,
        "trades": len(trades),
        "win_rate": len(wins) / len(trades) * 100,
        "pf": wins.sum() / abs(losses.sum()) if len(losses) else 0,
        "pnl": trades.sum()
    }

# ===============================
# RUN GRID SEARCH
# ===============================
results = []

for ema, sess, vol in itertools.product(EMA_LIST, USE_SESSION, USE_VOL_FILTER):
    r = run_backtest(ema, sess, vol)
    if r:
        results.append(r)

df_results = pd.DataFrame(results)

# ===============================
# SHOW BEST
# ===============================
print("\nTOP 10 BY PROFIT FACTOR\n")
print(df_results.sort_values("pf", ascending=False).head(10))

print("\nTOP 10 BY PNL\n")
print(df_results.sort_values("pnl", ascending=False).head(10))
