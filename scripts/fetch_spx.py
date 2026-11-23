"""
S&P 500 daily open / close (Yahoo Finance chart endpoint, no key).

FRED's SP500 series only keeps the last 12 months (licence), so the release-day reaction
of stocks (notebook section 5b) needs another source. Closes match FRED exactly on the
overlap (checked on 251 days).

Frozen extraction: the file is downloaded ONCE and shared on Drive, so every member works
on the same numbers. Re-running stops if the file exists; use --force to download again
(Yahoo may revise past values and the sample will end on a later day).

Output (in data/raw/market/ of the repo):
  spx_daily.parquet   one row per trading day: date (New York), open, close
                      (today's row is dropped: its close is not final yet)

Usage:  python scripts/fetch_spx.py            first download
        python scripts/fetch_spx.py --force    overwrite the frozen file
"""
import os, sys
import requests, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
OUT = os.path.join(ROOT, "data", "raw", "market"); os.makedirs(OUT, exist_ok=True)
FILE = os.path.join(OUT, "spx_daily.parquet")
if os.path.exists(FILE) and "--force" not in sys.argv:
    sys.exit(f"{FILE} already exists (frozen extraction). Use --force to download again.")

r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC",
                 params={"period1": int(pd.Timestamp("2020-01-01").timestamp()),
                         "period2": int(pd.Timestamp.now().timestamp()), "interval": "1d"},
                 headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
r.raise_for_status()
res = r.json()["chart"]["result"][0]
q = res["indicators"]["quote"][0]
spx = pd.DataFrame({"date": pd.to_datetime(res["timestamp"], unit="s", utc=True)
                            .tz_convert("America/New_York").tz_localize(None).normalize(),
                    "open": q["open"], "close": q["close"]}).dropna()
spx = spx[spx.date < pd.Timestamp.now(tz="America/New_York").tz_localize(None).normalize()]  # today's close not final yet
spx.to_parquet(FILE, index=False)
print(len(spx), "trading days,", spx.date.min().date(), "->", spx.date.max().date())
