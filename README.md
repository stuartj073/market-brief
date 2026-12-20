# Energy Market Brief

A Python tool that produces a short daily brief on the GB wholesale power market.
Each time it runs, it pulls the previous day's half-hourly prices from Elexon,
works out the key numbers (average price, daily high and low, peak vs off-peak,
change on the day before) and saves them as a Markdown brief in the `briefs/` folder.

It's designed as a quick morning snapshot: what power cost yesterday, when it was
most and least expensive, and how the day compared with the one before.

## Example output

From [18 December 2026](briefs/brief_2026-12-18.md):

| Measure | Value |
|---|---|
| Volume-weighted average | £148.34/MWh |
| Change vs previous day | £2.35/MWh (+1.6%) |
| Highest half-hour | £165.42/MWh at 10:00 |
| Lowest half-hour | £95.95/MWh at 23:30 |
| Peak (07:00-19:00) average | £157.03/MWh |
| Off-peak average | £137.87/MWh |
| Peak premium | £19.17/MWh |

## Data source

Prices come from Elexon's Insights API, using Market Index Data (MID) from the
APX provider. This gives a short-term wholesale price and traded volume for each
of the 48 half-hour settlement periods in a GB day, in £/MWh.

I chose it because it's the official source for GB market data, it's free, and
it needs no API key, so anyone can run the project.

Contains BMRS data © Elexon Limited copyright and database right.

## How it works

The script runs in four stages:

1. **Fetch** – `get_prices(day)` requests one day of data from the API.
2. **Clean** – the response is loaded into a pandas DataFrame, filtered to the
   requested day and sorted by settlement period. The API returns data newest
   first and includes the first period of the next day (49 records instead of 48),
   so both need fixing before any analysis.
3. **Analyse** – `summarise(df)` calculates the volume-weighted average, the
   highest and lowest half-hours, and the peak and off-peak averages.
4. **Write** – `write_brief()` compares the day with the one before and saves the
   brief as `briefs/brief_YYYY-MM-DD.md`.

## How to run it

```bash
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python fetch.py
```

The brief is saved in the `briefs/` folder.

## Design choices

- **Volume-weighted average rather than a plain average.** Each half-hour counts
  in proportion to how much power was traded, so busy periods matter more. This
  gives a truer picture of what power actually cost across the day.
- **Yesterday, not today.** When the script runs in the morning, today only has a
  few hours of data, which would give misleading averages and highs.
- **Peak defined as 07:00–19:00 (periods 15–38).** This is the standard GB peak
  block. The choice matters: the 15 December high fell at 07:00, right on the boundary.
- **A template, not AI, for the text.** Every number in the brief comes directly
  from the calculations, so nothing can be made up and every line can be checked.

## Limitations and next steps

- **Clock-change days.** GB days have 46 or 50 settlement periods when the clocks
  change, so the peak definition is slightly off on those two days a year.
- **Price alone doesn't explain movements.** For example, the daily highs at 07:00
  (15 Dec) and 10:00 (18 Dec) can't be explained from price data. Next step: add
  generation-by-fuel data (wind, gas, etc.) to show what drove prices.
- **Runs manually.** Next step: schedule it daily with GitHub Actions.
- **GB only.** Next step: add German day-ahead prices from the Energy-Charts API
  for comparison.
- **Possible extension:** an LLM-written summary paragraph, given only the
  calculated numbers so it can't invent figures.