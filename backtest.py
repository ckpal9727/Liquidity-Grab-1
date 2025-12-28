import pandas as pd

# ===============================
# CONFIG
# ===============================
INITIAL_CAPITAL = 10_000
RISK_PCT = 0.01
RR = 2.0
LOOKBACK = 3
EMA_LEN = 50

# ===============================
# LOAD DATA
# ===============================
df_1h = pd.read_csv("data/BTCUSD_1h.csv", parse_dates=["timestamp"])
df_15m = pd.read_csv("data/BTCUSD_15m.csv", parse_dates=["timestamp"])

df_1h.set_index("timestamp", inplace=True)
df_15m.set_index("timestamp", inplace=True)

# ===============================
# 1H TREND FILTER
# ===============================
df_1h["ema"] = df_1h["close"].ewm(span=EMA_LEN, adjust=False).mean()
df_1h["trend"] = df_1h["close"] > df_1h["ema"]

# ===============================
# 1H LIQUIDITY SWEEP
# ===============================
df_1h["prev_high"] = df_1h["high"].shift(1).rolling(LOOKBACK).max()
df_1h["prev_low"] = df_1h["low"].shift(1).rolling(LOOKBACK).min()

df_1h["sweep_up"] = (
    (df_1h["high"] > df_1h["prev_high"]) &
    (df_1h["close"] < df_1h["prev_high"])
)

df_1h["sweep_down"] = (
    (df_1h["low"] < df_1h["prev_low"]) &
    (df_1h["close"] > df_1h["prev_low"])
)

# ===============================
# MAP TO 15M
# ===============================
df_15m["hour"] = df_15m.index.floor("1H")
df_15m["is_first_15m"] = df_15m.index.minute == 0

df_15m["trend"] = df_15m["hour"].map(df_1h["trend"])
df_15m["sweep_up"] = df_15m["hour"].map(df_1h["sweep_up"]).fillna(False)
df_15m["sweep_down"] = df_15m["hour"].map(df_1h["sweep_down"]).fillna(False)

# ===============================
# BACKTEST ENGINE
# ===============================
capital = INITIAL_CAPITAL
risk_amount = INITIAL_CAPITAL * RISK_PCT

equity = []
trades = []

in_trade = False
entry = sl = tp = direction = None

for i in range(1, len(df_15m)):
    row = df_15m.iloc[i]
    prev = df_15m.iloc[i - 1]

    # ================= ENTRY =================
    if not in_trade and row["is_first_15m"]:

        # LONG: sell-side sweep + bullish trend
        if row["sweep_down"] and row["trend"]:
            entry = row["open"]
            sl = prev["low"]
            risk = entry - sl
            if risk > 0:
                tp = entry + RR * risk
                direction = "long"
                in_trade = True

        # SHORT: buy-side sweep + bearish trend
        elif row["sweep_up"] and not row["trend"]:
            entry = row["open"]
            sl = prev["high"]
            risk = sl - entry
            if risk > 0:
                tp = entry - RR * risk
                direction = "short"
                in_trade = True

    # ================= EXIT =================
    if in_trade:
        if direction == "long":
            if row["low"] <= sl:
                capital -= risk_amount
                trades.append(-risk_amount)
                in_trade = False
            elif row["high"] >= tp:
                capital += risk_amount * RR
                trades.append(risk_amount * RR)
                in_trade = False

        else:
            if row["high"] >= sl:
                capital -= risk_amount
                trades.append(-risk_amount)
                in_trade = False
            elif row["low"] <= tp:
                capital += risk_amount * RR
                trades.append(risk_amount * RR)
                in_trade = False

    equity.append(capital)

# ===============================
# METRICS
# ===============================
trades = pd.Series(trades)

wins = trades[trades > 0]
losses = trades[trades < 0]

win_rate = len(wins) / len(trades) * 100 if len(trades) else 0
profit_factor = wins.sum() / abs(losses.sum()) if len(losses) else 0
net_pnl = capital - INITIAL_CAPITAL
max_dd = (pd.Series(equity).cummax() - pd.Series(equity)).max()

# ===============================
# OUTPUT
# ===============================
print("\n===== BACKTEST RESULTS =====")
print(f"Trades        : {len(trades)}")
print(f"Win Rate      : {win_rate:.2f}%")
print(f"Profit Factor : {profit_factor:.2f}")
print(f"Net P&L       : ${net_pnl:.2f}")
print(f"Max Drawdown  : ${max_dd:.2f}")
print("============================")
