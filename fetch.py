import requests
import pandas as pd

URL = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index"
DATE = "2026-12-15"

params = {
    "from": "2026-12-15T00:00Z",
    "to": "2026-12-16T00:00Z",
    "dataProviders": "APXMIDP",
    "format": "json",
}

response = requests.get(URL, params=params, timeout=30)
response.raise_for_status()  # Raise an error for bad responses

records = response.json()["data"] 

df = pd.DataFrame(records)
df = df[df["settlementDate"] == DATE]
df = df.sort_values("settlementPeriod").reset_index(drop=True)

# --- Analysis ---
avg_price = df["price"].mean()
vwap = (df["price"] * df["volume"]).sum() / df["volume"].sum()

max_row = df.loc[df["price"].idxmax()]
min_row = df.loc[df["price"].idxmin()]

is_peak = df["settlementPeriod"].between(15, 38)
peak_avg = df[is_peak]["price"].mean()
offpeak_avg = df[~is_peak]["price"].mean()

print(f"Date: {DATE}")
print(f"Average price: £{avg_price:.2f}/MWh")
print(f"Volume-weighted average: £{vwap:.2f}/MWh")
print(f"Highest: £{max_row['price']:.2f} at {max_row['startTime'][11:16]}")
print(f"Lowest: £{min_row['price']:.2f} at {min_row['startTime'][11:16]}")
print(f"Peak (07:00-19:00) average: £{peak_avg:.2f}/MWh")
print(f"Off-peak average: £{offpeak_avg:.2f}/MWh")
print(f"Peak premium: £{peak_avg - offpeak_avg:.2f}/MWh")