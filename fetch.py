import requests
import pandas as pd
from datetime import date, timedelta
from pathlib import Path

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


def money(x):
    """Format a number as pounds, with any minus sign before the £."""
    sign = "-" if x < 0 else ""
    return f"{sign}£{abs(x):.2f}"


def write_brief(day, today, yesterday):
    """Build the brief text and save it as a Markdown file."""
    change = today["vwap"] - yesterday["vwap"]
    pct = change / yesterday["vwap"] * 100
    direction = "up" if change > 0 else "down"
    premium = today["peak_avg"] - today["offpeak_avg"]

    text = f"""#GB Power Market Brief: {day:%d %B %Y}

**Prices were {direction} {abs(pct):.1f}% on the previous day**, averaging {money(today['vwap'])}/MWh (volume-weighted).

| Measure | Value |
|---|---|
| Volume-weighted average | {money(today['vwap'])}/MWh |
| Change vs previous day | {money(change)}/MWh ({pct:+.1f}%) |
| Highest half-hour | {money(today['high'])}/MWh at {today['high_time']} |
| Lowest half-hour | {money(today['low'])}/MWh at {today['low_time']} |
| Peak (07:00-19:00) average | {money(today['peak_avg'])}/MWh |
| Off-peak average | {money(today['offpeak_avg'])}/MWh |
| Peak premium | {money(premium)}/MWh |

Times are UTC. Source: Elexon Market Index Data (APX).
Contains BMRS data © Elexon Limited copyright and database right.
"""
    folder = Path("briefs")
    folder.mkdir(exist_ok=True)
    path = folder / f"brief_{day}.md"
    path.write_text(text, encoding="utf-8")
    return path


DATE = date.today() - timedelta(days=1)

today = summarise(get_prices(DATE))
yesterday = summarise(get_prices(DATE - timedelta(days=1)))

path = write_brief(DATE, today, yesterday)
print(f"Brief saved to {path}")