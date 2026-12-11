"""
Kalshi BTC extraction — daily 5pm ET "above/below" contracts (series KXBTCD, legacy BTCD).

Sample: every daily event closing at 17:00 ET since 2024-03, all strikes.
        With --all: every hourly event (~13,600 events, several hours).
Safe to stop at any time (Ctrl+C): contracts are saved every 200 events, candles one file
per event; re-running continues where it stopped. Candles only for contracts with volume > 0.
Outputs (in data/raw/kalshi/btc/ of the repo):
  kalshi_btc_markets.parquet   one row per contract (strike, result, settlement BRTI value, volume...)
  candles/<event>.parquet      hourly candles per contract (yes bid/ask/last, volume, OI)
  kalshi_btc_candles.parquet   all candles concatenated (built at the end)

Markets settled before the Kalshi "historical cutoff" are served by /historical/*,
newer ones by the live endpoints. Re-running skips events already downloaded.

API format change (found 2026-11-30): the live endpoints now return "close_dollars", "volume_fp",
"open_interest_fp" instead of "close", "volume", "open_interest"; both formats are read.
With --refetch-live: re-download only the candles of "live" contracts that traded (the first run
stored them empty) and replace their rows in kalshi_btc_candles.parquet; nothing else is touched.
Contracts listed as "live" at download may have moved to /historical since (the cutoff advances):
candles() then falls back to /historical. --refetch-live --missing-only: only the live contracts
that still have no quoted candle.
"""
import os, sys, time, json, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests, pandas as pd

B = "https://api.elections.kalshi.com/trade-api/v2"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
OUT = os.path.join(ROOT, "data", "raw", "kalshi", "btc"); CAND = os.path.join(OUT, "candles")
os.makedirs(CAND, exist_ok=True)
S = requests.Session()
_lock = threading.Lock(); _last = [0.0]
MIN_GAP = 1 / 9  # Kalshi throttles above ~10 requests / second (unauthenticated)


def get(path, params=None):
    for attempt in range(30):
        with _lock:
            wait = _last[0] + MIN_GAP - time.time()
            if wait > 0: time.sleep(wait)
            _last[0] = time.time()
        try:
            r = S.get(B + path, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(2 ** attempt); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(min(1 + attempt, 5)); continue
        if r.status_code == 404:
            return None
        return r.json()
    raise RuntimeError(f"failed {path} {params}")


def paged(path, params, key):
    out, cur = [], None
    while True:
        p = dict(params)
        if cur: p["cursor"] = cur
        d = get(path, p) or {}
        out += d.get(key, []); cur = d.get("cursor")
        if not cur or not d.get(key): return out


def num(d, *keys):
    """First non-empty value among keys (old API: "close", "volume"; new API: "close_dollars", "volume_fp")."""
    for x in keys:
        if d is not None and d.get(x) is not None:
            return float(d[x])
    return None


def candles(row):
    o = int(pd.Timestamp(row.open_time).timestamp()); c = int(pd.Timestamp(row.close_time).timestamp()) + 3600
    p = {"period_interval": 60, "start_ts": o, "end_ts": c}
    if row.source == "historical":
        d = get(f"/historical/markets/{row.ticker}/candlesticks", p)
    else:
        d = get(f"/series/KXBTCD/markets/{row.ticker}/candlesticks", p)
        if not (d or {}).get("candlesticks"):   # moved to /historical since the download (the cutoff advances)
            d = get(f"/historical/markets/{row.ticker}/candlesticks", p)
    out = []
    for k in (d or {}).get("candlesticks", []):
        out.append({"ticker": row.ticker, "ts": k["end_period_ts"],
                    "yes_bid": num(k.get("yes_bid"), "close", "close_dollars"),
                    "yes_ask": num(k.get("yes_ask"), "close", "close_dollars"),
                    "last": num(k.get("price"), "close", "close_dollars"),
                    "prev": num(k.get("price"), "previous", "previous_dollars"),
                    "volume": num(k, "volume", "volume_fp"),
                    "open_interest": num(k, "open_interest", "open_interest_fp")})
    return out


# 0. --refetch-live: replace the candles of the traded "live" contracts, keep everything else ----
if "--refetch-live" in sys.argv:
    mk0 = pd.read_parquet(os.path.join(OUT, "kalshi_btc_markets.parquet"))
    live = mk0[mk0.source.eq("live") & pd.to_numeric(mk0.volume_fp, errors="coerce").gt(0)]
    if "--missing-only" in sys.argv:   # only the live contracts that still have no quoted candle
        have = pd.read_parquet(os.path.join(OUT, "kalshi_btc_candles.parquet"), columns=["ticker", "yes_bid"])
        live = live[~live.ticker.isin(have.ticker[have.yes_bid.notna()])]
    if "--test" in sys.argv:
        live = live.head(20)
    print(len(live), "live contracts with volume > 0 -> candles", flush=True)
    rows, failed, t0 = [], [], time.time()
    with ThreadPoolExecutor(8) as ex:
        futs = {ex.submit(candles, r): r.ticker for r in live.itertuples()}
        for i, f in enumerate(as_completed(futs), 1):
            try:
                rows += f.result()
            except Exception as err:
                failed.append(futs[f])
            if i % 1000 == 0:
                print(f"live candles: {i}/{len(live)} contracts, {(time.time() - t0) / 60:.1f} min", flush=True)
    new = pd.DataFrame(rows, columns=["ticker", "ts", "yes_bid", "yes_ask", "last", "prev", "volume", "open_interest"])
    new["ts"] = pd.to_datetime(new.ts, unit="s", utc=True)
    print(f"{len(new)} candle rows, bid filled {new.yes_bid.notna().mean():.1%}, failed contracts: {len(failed)}", flush=True)
    if "--test" in sys.argv:
        print(new.head(10).to_string()); sys.exit()
    if failed:
        sys.exit(f"{len(failed)} contracts failed (e.g. {failed[:3]}): file NOT modified, re-run the command")
    path = os.path.join(OUT, "kalshi_btc_candles.parquet")
    old = pd.read_parquet(path)
    out = pd.concat([old[~old.ticker.isin(live.ticker)], new], ignore_index=True)
    out.to_parquet(path)
    print(f"DONE: {len(new)} live candle rows replaced | {len(out)} rows in total, "
          f"{out.yes_bid.notna().mean():.1%} with a bid", flush=True)
    sys.exit()


# 1. list daily 17:00 events --------------------------------------------------
ev = paged("/events", {"series_ticker": "KXBTCD", "limit": 200}, "events")
ALL = "--all" in sys.argv   # uv run python scripts/fetch_kalshi_btc.py --all -> every hourly event
daily = sorted((e["event_ticker"] for e in ev if ALL or e["event_ticker"].endswith("17")), reverse=True)
print(len(daily), "all hourly events" if ALL else "daily 17:00 events", flush=True)

cutoff = pd.Timestamp(get("/historical/cutoff")["market_settled_ts"])


# 2. markets of each event -----------------------------------------------------
mk_path = os.path.join(OUT, "kalshi_btc_markets.parquet")
if os.path.exists(mk_path):
    mk = pd.read_parquet(mk_path)
    have = set(mk.event_ticker)
else:
    mk, have = pd.DataFrame(), set()

def markets_of(e):
    m = paged("/historical/markets", {"event_ticker": e, "limit": 1000}, "markets")
    src = "historical"
    if not m:
        m = paged("/markets", {"event_ticker": e, "limit": 1000}, "markets"); src = "live"
    for x in m: x["source"] = src
    return m

cols = ["event_ticker", "ticker", "source", "strike_type", "floor_strike", "cap_strike",
        "open_time", "close_time", "expiration_time", "status", "result",
        "expiration_value", "settlement_value_dollars", "volume_fp", "open_interest_fp"]
# only events already closed (future events are re-listed on a later run)
now = pd.Timestamp.now(tz="UTC")
closed = {e["event_ticker"] for e in ev
          if not e.get("strike_date") or pd.Timestamp(e["strike_date"]) < now}
todo = [e for e in daily if e not in have and (e in closed or e.startswith("BTCD"))]
# batches of 200 events, saved after each batch -> safe to stop (Ctrl+C) at any time
for b in range(0, len(todo), 200):
    rows = []
    with ThreadPoolExecutor(6) as ex:
        for f in as_completed([ex.submit(markets_of, e) for e in todo[b:b + 200]]):
            rows += f.result()
    if rows:
        mk = pd.concat([mk, pd.DataFrame(rows).reindex(columns=cols)]).drop_duplicates("ticker")
        mk.to_parquet(mk_path)
    print(f"markets: {min(b + 200, len(todo))}/{len(todo)} events saved", flush=True)
mk = mk[mk.status.isin(["finalized", "settled"])]
print(len(mk), "settled contracts in", mk.event_ticker.nunique(), "events", flush=True)
# candles only for contracts that traded at least once (40% of strikes never trade;
# they keep their row in kalshi_btc_markets.parquet with their result)
mk = mk[mk.volume_fp.astype(float) > 0]
print(len(mk), "contracts with volume > 0 -> candles", flush=True)


# 3. hourly candles (candles() is defined at the top) ------------------------------
def do_event(e, g):
    path = os.path.join(CAND, f"{e}.parquet")
    if os.path.exists(path): return 0
    rows = []
    for r in g.itertuples(): rows += candles(r)
    pd.DataFrame(rows, columns=["ticker", "ts", "yes_bid", "yes_ask", "last", "prev",
                                "volume", "open_interest"]).to_parquet(path)
    return len(rows)

groups = list(mk.groupby("event_ticker"))
done = 0; t0 = time.time()
with ThreadPoolExecutor(8) as ex:
    futs = [ex.submit(do_event, e, g) for e, g in groups]
    for f in as_completed(futs):
        try:
            f.result()
        except Exception as err:  # one failing event must not stop the run; it is retried next run
            print("skipped (retry on next run):", err, flush=True)
        done += 1
        if done % 25 == 0:
            el = time.time() - t0
            print(f"candles: {done}/{len(groups)} events, {el/60:.1f} min", flush=True)

# 4. concatenate ------------------------------------------------------------------
parts = [pd.read_parquet(os.path.join(CAND, f)) for f in sorted(os.listdir(CAND)) if f.endswith(".parquet")]
cd = pd.concat(parts, ignore_index=True)
cd["ts"] = pd.to_datetime(cd.ts, unit="s", utc=True)
cd.to_parquet(os.path.join(OUT, "kalshi_btc_candles.parquet"))
print("DONE", len(cd), "candle rows,", cd.ticker.nunique(), "contracts", flush=True)
