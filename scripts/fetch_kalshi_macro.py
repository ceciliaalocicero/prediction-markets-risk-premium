"""
Kalshi macro extraction — contracts + daily prices (block 2).

Series: Fed (KXFED, KXFEDDECISION), CPI (KXCPI, KXCPIYOY, KXCPICORE, KXCPICOREYOY)
and the control group where YES is a "good" state (KXPAYROLLS, KXGDP) or another
bad state (KXU3, unemployment).

Outputs (in data/raw/kalshi/macro/ of the repo):
  kalshi_macro_markets.parquet   one row per settled contract (strike, result, released value...)
  kalshi_macro_candles.parquet   daily candles per contract (yes bid/ask close, last, volume, OI)

Safe to stop at any time: candles are saved every 200 contracts; re-running skips
contracts already downloaded (contracts that returned no candle are retried).
"""
import os, time
import requests, pandas as pd

B = "https://api.elections.kalshi.com/trade-api/v2"
SERIES = ["KXFED", "KXFEDDECISION", "KXCPI", "KXCPIYOY", "KXCPICORE", "KXCPICOREYOY",
          "KXPAYROLLS", "KXU3", "KXGDP"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
OUT = os.path.join(ROOT, "data", "raw", "kalshi", "macro"); os.makedirs(OUT, exist_ok=True)
MK, CD = os.path.join(OUT, "kalshi_macro_markets.parquet"), os.path.join(OUT, "kalshi_macro_candles.parquet")
S = requests.Session()


def get(path, params):
    for a in range(30):
        time.sleep(0.11)                       # ~9 requests / second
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


# 1. contracts ---------------------------------------------------------------------
if not os.path.exists(MK):
    rows = []
    for s in SERIES:
        hist = paged("/historical/markets", {"series_ticker": s, "limit": 1000}, "markets")
        for m in hist: m["source"] = "historical"
        evs = paged("/events", {"series_ticker": s, "limit": 200, "with_nested_markets": "true"}, "events")
        live = [m for e in evs for m in e.get("markets", [])]
        for m in live: m["source"] = "live"
        for m in hist + live: m["series"] = s
        rows += hist + live
        print(f"{s}: {len(hist)} historical + {len(live)} live", flush=True)
    cols = ["series", "event_ticker", "ticker", "source", "title", "strike_type", "floor_strike",
            "cap_strike", "open_time", "close_time", "expiration_time", "status", "result",
            "expiration_value", "volume_fp", "open_interest_fp", "rules_primary"]
    mk = pd.DataFrame(rows).reindex(columns=cols).drop_duplicates("ticker", keep="first")
    mk = mk[mk.status.isin(["finalized", "settled"]) & mk.result.isin(["yes", "no"])]
    mk.to_parquet(MK)
mk = pd.read_parquet(MK)
print(len(mk), "settled yes/no contracts in", mk.event_ticker.nunique(), "events", flush=True)


# 2. daily candles -------------------------------------------------------------------
def candles(r):
    p = {"period_interval": 1440,
         "start_ts": int(pd.Timestamp(r.open_time).timestamp()),
         "end_ts": int(pd.Timestamp(r.close_time).timestamp()) + 86400}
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
todo = mk[~mk.ticker.isin(have)]
print(len(todo), "contracts to download", flush=True)
rows = []
for i, r in enumerate(todo.itertuples(), 1):
    try:
        rows += candles(r)
    except Exception as err:
        print("skipped", r.ticker, err, flush=True)
    if i % 200 == 0 or i == len(todo):
        done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True); rows = []
        done.to_parquet(CD); print(f"candles: {i}/{len(todo)} contracts saved", flush=True)

print("DONE", len(done), "daily candles,", done.ticker.nunique() if len(done) else 0, "contracts", flush=True)
