"""
Deribit extraction — BTC options trades (to build risk-neutral probabilities), BTC index, DVOL.

Outputs (in data/raw/options/ of the repo):
  deribit_days/<YYYY-MM-DD>.parquet   option trades of that day, only options expiring within 14 days
  deribit_options_trades.parquet all days concatenated
  btc_perp_hourly.parquet        BTC-PERPETUAL hourly OHLC (spot proxy; trades also carry index_price)
  dvol_hourly.parquet            Deribit implied-volatility index (DVOL), hourly
Re-running skips days already downloaded.
"""
import os, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests, pandas as pd

HIST = "https://history.deribit.com/api/v2/public/"
LIVE = "https://www.deribit.com/api/v2/public/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
OUT = os.path.join(ROOT, "data", "raw", "options"); DAYS = os.path.join(OUT, "deribit_days")
os.makedirs(DAYS, exist_ok=True)
START, END = pd.Timestamp("2024-03-01", tz="UTC"), pd.Timestamp.now(tz="UTC").normalize()
MAX_DAYS_TO_EXPIRY = 14


def call(base, method, params):
    for a in range(8):
        try:
            r = requests.get(base + method, params=params, timeout=60)
            if r.status_code == 200: return r.json()["result"]
        except requests.RequestException:
            pass
        time.sleep(2 ** a)
    raise RuntimeError(f"{method} {params}")


def expiry_of(instr):  # BTC-26JAN24-58000-C -> 2024-01-26 08:00 UTC
    return pd.to_datetime(instr.split("-")[1], format="%d%b%y").tz_localize("UTC") + pd.Timedelta(hours=8)


def day(d):
    path = os.path.join(DAYS, f"{d.date()}.parquet")
    if os.path.exists(path): return 0
    s, end = int(d.timestamp() * 1000), int((d + pd.Timedelta(days=1)).timestamp() * 1000) - 1
    rows = []
    while True:
        r = call(HIST, "get_last_trades_by_currency_and_time",
                 {"currency": "BTC", "kind": "option", "start_timestamp": s, "end_timestamp": end,
                  "count": 1000, "sorting": "desc"})
        tr = r["trades"]; rows += tr
        if not r.get("has_more") or not tr: break
        end = tr[-1]["timestamp"] - 1
    df = pd.DataFrame(rows)
    if df.empty:
        df.to_parquet(path); return 0
    df = df[["timestamp", "instrument_name", "price", "mark_price", "iv", "index_price",
             "amount", "direction"]].drop_duplicates()
    df["ts"] = pd.to_datetime(df.timestamp, unit="ms", utc=True)
    parts = df.instrument_name.str.split("-", expand=True)
    df["expiry"] = parts[1].map(lambda x: pd.to_datetime(x, format="%d%b%y")).dt.tz_localize("UTC") + pd.Timedelta(hours=8)
    df["strike"] = parts[2].astype(float); df["cp"] = parts[3]
    df = df[(df.expiry - df.ts) <= pd.Timedelta(days=MAX_DAYS_TO_EXPIRY)].drop(columns="timestamp")
    df.to_parquet(path)
    return len(df)


days = list(pd.date_range(START, END - pd.Timedelta(days=1), freq="D"))
t0 = time.time(); n = 0
with ThreadPoolExecutor(4) as ex:
    futs = {ex.submit(day, d): d for d in days}
    for i, f in enumerate(as_completed(futs)):
        n += f.result()
        if i % 25 == 0:
            print(f"deribit days {i}/{len(days)}  rows {n:,}  {(time.time()-t0)/60:.1f} min", flush=True)

# concatenate
parts = [pd.read_parquet(os.path.join(DAYS, f)) for f in sorted(os.listdir(DAYS)) if f.endswith(".parquet")]
tr = pd.concat([p for p in parts if len(p)], ignore_index=True)
tr.to_parquet(os.path.join(OUT, "deribit_options_trades.parquet"))
print("options trades:", len(tr), flush=True)

# BTC index (hourly) and DVOL (hourly) via chart endpoints, in 30-day chunks
def chunks(fn):
    out = []; a = START
    while a < END:
        b = min(a + pd.Timedelta(days=30), END)
        out.append(fn(int(a.timestamp() * 1000), int(b.timestamp() * 1000))); a = b
    return out

perp = chunks(lambda a, b: call(LIVE, "get_tradingview_chart_data",
                                {"instrument_name": "BTC-PERPETUAL", "start_timestamp": a,
                                 "end_timestamp": b, "resolution": "60"}))
px = pd.concat([pd.DataFrame({k: r[k] for k in ["ticks", "open", "high", "low", "close", "volume"]}) for r in perp])
px["ts"] = pd.to_datetime(px.ticks, unit="ms", utc=True)
px.drop(columns="ticks").drop_duplicates("ts").to_parquet(os.path.join(OUT, "btc_perp_hourly.parquet"))

dv = chunks(lambda a, b: call(LIVE, "get_volatility_index_data",
                              {"currency": "BTC", "start_timestamp": a, "end_timestamp": b, "resolution": "3600"}))
dvol = pd.DataFrame([x for r in dv for x in r["data"]], columns=["ts", "open", "high", "low", "close"])
dvol["ts"] = pd.to_datetime(dvol.ts, unit="ms", utc=True)
dvol.drop_duplicates("ts").to_parquet(os.path.join(OUT, "dvol_hourly.parquet"))
print("DONE perp", len(px), "dvol", len(dvol), flush=True)
