"""
Stage 4 (part) — FRED / ALFRED series for the risk-premium project (README section 5.3).

Reads FRED_API_KEY from the repo's .env (never printed). Writes to data/raw/fred/:
  fred_daily_monthly.parquet   latest-vintage observations, long format (series_id, date, value)
  alfred_first_release.parquet first-release values (ALFRED, output_type=4) for the
                               macro releases Kalshi settles on (CPI, core CPI, payrolls,
                               unemployment, GDP), long format with the release date
  fred_series_info.parquet     title, units, frequency, last update of each series

Run from the repo root:  uv run python scripts/fetch_fred.py   (or python3 scripts/fetch_fred.py)
"""
import os, time
from pathlib import Path
import requests, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "fred"; OUT.mkdir(parents=True, exist_ok=True)
START = "2020-01-01"
API = "https://api.stlouisfed.org/fred"


def api_key():
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("FRED_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("FRED_API_KEY missing in .env")

KEY = api_key()

# latest-vintage series: id -> role
SERIES = {
    # Fed policy & money markets
    "DFEDTARU": "Fed target range upper bound", "DFEDTARL": "Fed target range lower bound",
    "EFFR": "effective fed funds rate", "SOFR": "SOFR",
    # Treasury curve (free substitute for fed funds futures)
    "DTB4WK": "4-week T-bill", "DGS3MO": "3-month Treasury", "DGS2": "2-year Treasury",
    "DGS10": "10-year Treasury", "T10Y3M": "10y-3m term spread", "T10Y2Y": "10y-2y term spread",
    # equity & risk state
    "SP500": "S&P 500 index", "VIXCLS": "VIX", "BAA10Y": "Baa-10y credit spread",
    "BAMLH0A0HYM2": "high-yield OAS", "NFCI": "Chicago Fed financial conditions",
    # business cycle (Piazzesi-Swanson predictors)
    "PAYEMS": "nonfarm payrolls", "UNRATE": "unemployment rate", "CFNAI": "Chicago Fed activity index",
    "INDPRO": "industrial production",
    # inflation (latest vintage) and expectations
    "CPIAUCSL": "CPI all items SA", "CPILFESL": "core CPI SA",
    # BLS headline y/y uses the NOT seasonally adjusted indexes (checked against Kalshi
    # settlements); NSA indexes are never revised, so the latest vintage = first release
    "CPIAUCNS": "CPI all items NSA", "CPILFENS": "core CPI NSA", "T5YIE": "5y breakeven inflation",
    "T10YIE": "10y breakeven inflation", "MICH": "Michigan 1y inflation expectations",
    # GDP
    "GDPC1": "real GDP", "A191RL1Q225SBEA": "real GDP growth, annualised q/q",
    # uncertainty
    "USEPUINDXD": "economic policy uncertainty (daily)",
}

# first releases (ALFRED) for the outcomes Kalshi settles on: id -> transformations.
# ALFRED gives first releases in levels only ("lin"); changes are computed *as published on
# the release day* by querying that day's vintage (realtime_start = realtime_end = release date).
FIRST_RELEASE = {
    "CPIAUCSL": ["pch"],                 # m/m %, seasonally adjusted (Kalshi KXCPI)
    "CPILFESL": ["pch"],                 # core m/m % SA (KXCPICORE)
    "PAYEMS": ["chg"],                   # monthly change in payrolls, thousands (KXPAYROLLS)
    "UNRATE": [],                        # level is the outcome (KXU3)
    "A191RL1Q225SBEA": [],               # advance GDP growth, level (KXGDP)
}


def get(path, **params):
    params.update(api_key=KEY, file_type="json")
    for a in range(6):
        r = requests.get(f"{API}/{path}", params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(2 + 2 * a); continue
        raise RuntimeError(f"{path} {params.get('series_id')}: HTTP {r.status_code} {r.text[:200]}")
    raise RuntimeError(f"{path} failed after retries")


# 1. latest vintage ----------------------------------------------------------------
rows, info = [], []
for sid, role in SERIES.items():
    obs = get("series/observations", series_id=sid, observation_start=START)["observations"]
    meta = get("series", series_id=sid)["seriess"][0]
    rows += [{"series_id": sid, "date": o["date"], "value": o["value"]} for o in obs]
    info.append({"series_id": sid, "role": role, "title": meta["title"], "units": meta["units_short"],
                 "frequency": meta["frequency_short"], "last_updated": meta["last_updated"]})
    print(f"{sid:16s} {len(obs):6d} obs  {meta['frequency_short']:>2s}  {meta['title'][:60]}", flush=True)
    time.sleep(0.3)

df = pd.DataFrame(rows)
df["date"] = pd.to_datetime(df.date)
df["value"] = pd.to_numeric(df.value, errors="coerce")      # FRED uses "." for missing
df.to_parquet(OUT / "fred_daily_monthly.parquet")
pd.DataFrame(info).to_parquet(OUT / "fred_series_info.parquet")

# 2. first releases (ALFRED) -------------------------------------------------------
fr = []
for sid, transforms in FIRST_RELEASE.items():
    first = get("series/observations", series_id=sid, observation_start=START, output_type=4,
                realtime_start="2020-01-01", realtime_end="9999-12-31")["observations"]
    fr += [{"series_id": sid, "units": "lin", "date": o["date"], "first_release_date": o["realtime_start"],
            "value": o["value"]} for o in first]
    for u in transforms:                 # value of each period as published on its release day
        for o in first:
            v = get("series/observations", series_id=sid, units=u, observation_start=o["date"],
                    observation_end=o["date"], realtime_start=o["realtime_start"],
                    realtime_end=o["realtime_start"])["observations"]
            if v:
                fr.append({"series_id": sid, "units": u, "date": o["date"],
                           "first_release_date": o["realtime_start"], "value": v[-1]["value"]})
            time.sleep(0.15)
    print(f"ALFRED {sid:16s} {len(first):4d} first releases, transforms {transforms}", flush=True)

fr = pd.DataFrame(fr)
fr["date"] = pd.to_datetime(fr.date); fr["first_release_date"] = pd.to_datetime(fr.first_release_date)
# y/y % from the unrevised NSA indexes (Kalshi KXCPIYOY / KXCPICOREYOY), release date = SA release
rel = fr[(fr.series_id == "CPIAUCSL") & (fr.units == "lin")].set_index("date").first_release_date
for sid in ["CPIAUCNS", "CPILFENS"]:
    s = df[df.series_id == sid].set_index("date").value.sort_index()
    yoy = (100 * (s / s.shift(12) - 1)).dropna()
    fr = pd.concat([fr, pd.DataFrame({"series_id": sid, "units": "pc1", "date": yoy.index,
                                      "first_release_date": rel.reindex(yoy.index).values,
                                      "value": yoy.values})], ignore_index=True)
fr["value"] = pd.to_numeric(fr.value, errors="coerce")
fr.to_parquet(OUT / "alfred_first_release.parquet")
print("DONE", len(df), "latest-vintage obs,", len(fr), "first-release obs ->", OUT, flush=True)
