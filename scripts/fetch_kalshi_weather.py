"""
Kalshi weather placebo — daily high-temperature contracts (README section 3.4, H2).

Weather outcomes carry no systematic (market) risk, so a risk premium predicts they are
priced fairly, while a favourite-longshot bias predicts cheap tails are overpriced anyway.
Same platform, same traders, same price levels -> the cleanest longshot benchmark.

Series: NYC and Chicago (from Aug 2021), Miami and Austin (from May 2023).
Each day = one event with ~6 contracts: 4 two-degree bins ("between") + 2 tails
("greater" above the top bin, "less" below the bottom bin). Contracts live ~1-2 days,
so candles are HOURLY.

Outputs (in data/raw/kalshi/weather/ of the repo):
  kalshi_weather_markets.parquet   one row per settled contract (strike type, bounds, result, observed max)
  kalshi_weather_candles.parquet   hourly candles (yes bid/ask close, last, volume, OI) for traded contracts

Safe to stop at any time: candles saved every 500 contracts; re-running skips what is done.
"""
import os, sys, time
import requests, pandas as pd

B = "https://api.elections.kalshi.com/trade-api/v2"
SERIES = ["KXHIGHNY", "KXHIGHCHI", "KXHIGHMIA", "KXHIGHAUS"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
OUT = os.path.join(ROOT, "data", "raw", "kalshi", "weather"); os.makedirs(OUT, exist_ok=True)
MK, CD = os.path.join(OUT, "kalshi_weather_markets.parquet"), os.path.join(OUT, "kalshi_weather_candles.parquet")
# --reverse: start from the END of the contract list and write to a separate file, so a second
# machine (other IP = its own rate limit) can work in parallel; merge the two files afterwards.
REVERSE = "--reverse" in sys.argv
if REVERSE:
    CD = os.path.join(OUT, "kalshi_weather_candles_rev.parquet")
S = requests.Session()


def get(path, params):
    for a in range(30):
        time.sleep(0.11)                       # ~9 requests / second (Kalshi public limit ~10/s)
        try:
            r = S.get(B + path, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(min(1 + a, 5)); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(min(1 + a, 5)); continue
        return r.json() if r.status_code == 200 else None
    raise RuntimeError(f"failed {path} {params}")


def paged(path, params, key):
    out, cur = [], None
    while True:
        p = dict(params)
        if cur: p["cursor"] = cur
        d = get(path, p) or {}
        out += d.get(key, []); cur = d.get("cursor")
        if not cur or not d.get(key): return out


# 1. contracts (historical tier + live tier) ------------------------------------------
if not os.path.exists(MK):
    rows = []
    for s in SERIES:
        hist = paged("/historical/markets", {"series_ticker": s, "limit": 1000}, "markets")
        for m in hist: m["source"] = "historical"
        live = paged("/markets", {"series_ticker": s, "status": "settled", "limit": 1000}, "markets")
        for m in live: m["source"] = "live"
        for m in hist + live: m["series"] = s
        rows += hist + live
        print(f"{s}: {len(hist)} historical + {len(live)} live", flush=True)
    cols = ["series", "event_ticker", "ticker", "source", "strike_type", "floor_strike", "cap_strike",
            "open_time", "close_time", "status", "result", "expiration_value", "volume_fp",
            "open_interest_fp", "rules_primary"]
    mk = pd.DataFrame(rows).reindex(columns=cols).drop_duplicates("ticker", keep="first")
    mk = mk[mk.status.isin(["finalized", "settled"]) & mk.result.isin(["yes", "no"])]
    mk.to_parquet(MK)
mk = pd.read_parquet(MK)
print(len(mk), "settled contracts in", mk.event_ticker.nunique(), "days", flush=True)


# 2. hourly candles for contracts that traded ---------------------------------------
def candles(r):
    p = {"period_interval": 60,
         "start_ts": int(pd.Timestamp(r.open_time).timestamp()),
         "end_ts": int(pd.Timestamp(r.close_time).timestamp()) + 3600}
    path = (f"/historical/markets/{r.ticker}/candlesticks" if r.source == "historical"
            else f"/series/{r.series}/markets/{r.ticker}/candlesticks")
    d = get(path, p) or {}
    def f(x, *keys):
        """First non-empty value among keys (old API: "close", "volume"; new API: "close_dollars", "volume_fp")."""
        for k in keys:
            if x and x.get(k) is not None:
                return float(x[k])
        return None
    return [{"ticker": r.ticker, "ts": k["end_period_ts"],
             "yes_bid": f(k.get("yes_bid"), "close", "close_dollars"),
             "yes_ask": f(k.get("yes_ask"), "close", "close_dollars"),
             "last": f(k.get("price"), "close", "close_dollars"),
             "volume": f(k, "volume", "volume_fp"),
             "open_interest": f(k, "open_interest", "open_interest_fp")} for k in d.get("candlesticks", [])]

done = pd.read_parquet(CD) if os.path.exists(CD) else pd.DataFrame()
have = set(done.ticker) if len(done) else set()
other = CD.replace("_rev.parquet", ".parquet") if REVERSE else CD.replace(".parquet", "_rev.parquet")
if os.path.exists(other):                      # contracts already done by the other direction
    have |= set(pd.read_parquet(other, columns=["ticker"]).ticker)
todo = mk[(mk.volume_fp.astype(float) > 0) & ~mk.ticker.isin(have)]
if REVERSE:
    todo = todo.iloc[::-1]
print(len(todo), "traded contracts to download", flush=True)
rows = []
for i, r in enumerate(todo.itertuples(), 1):
    try:
        rows += candles(r)
    except Exception as err:
        print("skipped", r.ticker, err, flush=True)
    if i % 500 == 0 or i == len(todo):
        done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True); rows = []
        done.to_parquet(CD); print(f"candles: {i}/{len(todo)} contracts saved", flush=True)

print("DONE", len(done), "hourly candles,", done.ticker.nunique() if len(done) else 0, "contracts", flush=True)
