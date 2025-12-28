import pandas as pd

def check_gaps(csv_path):
    df = pd.read_csv(csv_path, parse_dates=["timestamp"])
    df = df.sort_values("timestamp")
    
    print(f"Total rows: {len(df)}")
    print(f"Start: {df['timestamp'].iloc[0]}")
    print(f"End: {df['timestamp'].iloc[-1]}")
    
    gaps_found = 0
    for i in range(1, len(df)):
        diff = (df['timestamp'].iloc[i] - df['timestamp'].iloc[i-1]).total_seconds()
        if diff != 3600:
            print(f"Gap: {df['timestamp'].iloc[i-1]} to {df['timestamp'].iloc[i]} (Diff: {diff}s)")
            gaps_found += 1
            if gaps_found > 10:
                 break

if __name__ == "__main__":
    check_gaps("f:/ALGO/Liquividity grab/data/BTCUSD_1h.csv")
