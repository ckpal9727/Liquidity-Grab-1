import pandas as pd

def extract_clean_segment(csv_path, output_path):
    df = pd.read_csv(csv_path, parse_dates=["timestamp"])
    df = df.sort_values("timestamp")
    
    segments = []
    current_segment = [df.iloc[0]]
    
    for i in range(1, len(df)):
        diff = (df['timestamp'].iloc[i] - df['timestamp'].iloc[i-1]).total_seconds()
        if diff == 3600:
            current_segment.append(df.iloc[i])
        else:
            segments.append(pd.DataFrame(current_segment))
            current_segment = [df.iloc[i]]
    segments.append(pd.DataFrame(current_segment))
    
    longest_segment = max(segments, key=len)
    longest_segment.to_csv(output_path, index=False)
    
    print(f"Longest segment: {len(longest_segment)} candles.")
    print(f"Range: {longest_segment['timestamp'].min()} to {longest_segment['timestamp'].max()}")

if __name__ == "__main__":
    extract_clean_segment(
        "f:/ALGO/Liquividity grab/data/BTCUSD_1h.csv",
        "f:/ALGO/Liquividity grab/data/BTCUSD_1h_clean.csv"
    )
