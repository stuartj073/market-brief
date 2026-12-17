import requests

URL = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index"

params = {
    "from": "2026-12-15T00:00Z",
    "to": "2026-12-16T00:00Z",
    "dataProviders": "APXMIDP",
    "format": "json",
}

response = requests.get(URL, params=params, timeout=30)
response.raise_for_status()  # Raise an error for bad responses

records = response.json()["data"] 
print(len(records), "records")
print(records[0])