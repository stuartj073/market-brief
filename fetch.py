import requests
import pandas as pd
from datetime import date, timedelta

URL = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index"


def get_prices(day):
    """Fetch and clean one day of GB market index prices."""
    next_day = day + timedelta(days=1)
    params = {
        "from": f"{day}T00:00Z",
        "to": f"{next_day}T00:00Z",
        "dataProviders": "APXMIDP",
        "format": "json",
    }
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()

    df = pd.DataFrame(response.json()["data"])
    df = df[df["settlementDate"] == str(day)]
    df = df.sort_values("settlementPeriod").reset_index(drop=True)
    return df


def summarise(df):
    """Work out the key numbers for one day."""
    max_row = df.loc[df["price"].idxmax()]
    min_row = df.loc[df["price"].idxmin()]
    is_peak = df["settlementPeriod"].between(15, 38)

    return {
        "avg": df["price"].mean(),
        "vwap": (df["price"] * df["volume"]).sum() / df["volume"].sum(),
        "high": max_row["price"],
        "high_time": max_row["startTime"][11:16],
        "low": min_row["price"],
        "low_time": min_row["startTime"][11:16],
        "peak_avg": df[is_peak]["price"].mean(),
        "offpeak_avg": df[~is_peak]["price"].mean(),
    }


date.today() - timedelta(days=1)

today = summarise(get_prices(DATE))
yesterday = summarise(get_prices(DATE - timedelta(days=1)))

change = today["vwap"] - yesterday["vwap"]
pct = change / yesterday["vwap"] * 100

print(f"Date: {DATE}")
print(f"Volume-weighted average: £{today['vwap']:.2f}/MWh")
print(f"Change vs previous day: £{change:+.2f}/MWh ({pct:+.1f}%)")
print(f"Highest: £{today['high']:.2f} at {today['high_time']}")
print(f"Lowest: £{today['low']:.2f} at {today['low_time']}")
print(f"Peak premium: £{today['peak_avg'] - today['offpeak_avg']:.2f}/MWh")