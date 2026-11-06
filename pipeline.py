"""Shared code for the project: do prediction markets price financial risk like financial markets do?

One file on purpose: everything the team writes that is reused (data download, cleaning, tests,
models) lives here as functions, and the notebook calls them. Each stage has an owner (see README).

Run a stage from the terminal:   uv run python pipeline.py calendar
List the stages:                 uv run python pipeline.py --help
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

DATA = Path("data")
START, END = "2022-01-01", "2026-11-06"   # sample window; adjust after the smoke test
EPS = 1e-6

# --------------------------------------------------------------------------------------
# Helpers (implemented): cached downloads, scoring, calibration, ladder -> distribution
# --------------------------------------------------------------------------------------
_last_call = 0.0


def cached_get(url: str, params: dict | None = None, cache_dir: str | Path = DATA / "_cache",
               min_interval_s: float = 0.15, max_retries: int = 5, timeout: int = 30,
               headers: dict | None = None):
    """GET `url`, return parsed JSON. Every response is saved to disk, so nobody downloads twice
    and a rate limit never blocks the team. Waits between calls and backs off on HTTP 429."""
    global _last_call
    params = params or {}
    key = hashlib.sha256((url + json.dumps(params, sort_keys=True)).encode()).hexdigest()
    path = Path(cache_dir) / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text())
    for attempt in range(max_retries):
        wait = min_interval_s - (time.time() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.time()
        r = requests.get(url, params=params, headers=headers, timeout=timeout)
        if r.status_code == 429:
            time.sleep(float(r.headers.get("Retry-After", 2 ** attempt)))
            continue
        r.raise_for_status()
        data = r.json()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        return data
    raise RuntimeError(f"Gave up after {max_retries} attempts (rate limited?): {url}")


def _clip(p):
    return np.clip(np.asarray(p, dtype=float), EPS, 1 - EPS)


def brier(p, y) -> float:
    """Mean squared error of probability forecasts (lower is better)."""
    return float(np.mean((_clip(p) - np.asarray(y, dtype=float)) ** 2))


def log_score(p, y) -> float:
    """Average negative log-likelihood (lower is better)."""
    p, y = _clip(p), np.asarray(y, dtype=float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def reliability_table(p, y, bins: int = 10) -> pd.DataFrame:
    """Mean price vs realised frequency per probability bin. gap = price - frequency
    (positive = contracts priced above how often the outcome happens)."""
    df = pd.DataFrame({"p": np.asarray(p, float), "y": np.asarray(y, float)})
    df["bin"] = pd.cut(df["p"], np.linspace(0, 1, bins + 1), include_lowest=True)
    out = df.groupby("bin", observed=True).agg(n=("y", "size"), mean_price=("p", "mean"),
                                               freq=("y", "mean")).reset_index()
    out["gap"] = out["mean_price"] - out["freq"]
    return out


def mean_premium(p, y, by=None):
    """Average (price - outcome): zero if prices are unbiased probabilities."""
    df = pd.DataFrame({"p": np.asarray(p, float), "y": np.asarray(y, float)})
    df["premium"] = df["p"] - df["y"]
    if by is None:
        return float(df["premium"].mean())
    df["by"] = np.asarray(by)
    return df.groupby("by")["premium"].agg(["mean", "count", "std"])


def calibration_regression(p, y, groups=None, bad=None):
    """Logit of outcome on logit(price). Calibrated <=> intercept 0 and slope 1.
    With `bad` (0/1 for bad-state contracts) it adds `bad` and `bad*logit_p`: a risk premium shows up
    as a negative `bad` effect. Standard errors are clustered by `groups` (e.g. event id)."""
    import statsmodels.api as sm
    p = _clip(p)
    x = pd.DataFrame({"const": 1.0, "logit_p": np.log(p / (1 - p))})
    if bad is not None:
        x["bad"] = np.asarray(bad, dtype=float)
        x["bad_x_logit_p"] = x["bad"] * x["logit_p"]
    model = sm.GLM(np.asarray(y, dtype=float), x, family=sm.families.Binomial())
    if groups is not None:
        return model.fit(cov_type="cluster", cov_kwds={"groups": np.asarray(groups)})
    return model.fit()


def ladder_to_buckets(strikes, prices):
    """Ladder of P(X >= k) prices -> probabilities of [X<k1], [k1<=X<k2], ..., [X>=kn].
    Forces the ladder to be non-increasing first (isotonic regression), so the result sums to 1."""
    from sklearn.isotonic import IsotonicRegression
    k = np.asarray(strikes, float)
    s = np.asarray(prices, float)
    order = np.argsort(k)
    k, s = k[order], s[order]
    s = IsotonicRegression(increasing=False, y_min=0.0, y_max=1.0).fit_transform(k, s)
    return k, np.concatenate([[1 - s[0]], s[:-1] - s[1:], [s[-1]]])


# --------------------------------------------------------------------------------------
# Pipeline stages (TODO). Owner = who writes it. Keep inputs/outputs in data/.
# --------------------------------------------------------------------------------------
def stage_calendar():
    """Owner: ___. Build data/events.csv: FOMC (14:00 ET) and CPI (08:30 ET) events, UTC + ET times,
    flag irregular events (unscheduled meetings, CPI delayed by the Oct-Nov 2025 shutdown)."""
    raise NotImplementedError


def stage_kalshi():
    """Owner: ___. Discover Fed/CPI series by keyword, download events, markets (with settlement rules
    and strikes), trades or candles. Save raw responses untouched. Verify endpoints in the docs first."""
    raise NotImplementedError


def stage_polymarket():
    """Owner: ___. Discover Fed, CPI and Bitcoin markets; download price history and/or trades;
    map outcome buckets to Kalshi's where possible."""
    raise NotImplementedError


def stage_outcomes():
    """Owner: ___. First-release CPI (ALFRED vintages), Fed target range (FRED), and the two
    'bad-state' labels (ex ante; market-based via equity reaction)."""
    raise NotImplementedError


def stage_harmonise():
    """Owner: ___. One schema for both venues, UTC timestamps, prices in [0,1] (NO at q = YES at 1-q),
    ladders turned into distributions with ladder_to_buckets."""
    raise NotImplementedError


def stage_panel():
    """Owner: ___. One row per contract x horizon (30d, 7d, 1d, 1h before resolution) -> data/panel.parquet.
    Price must be observed strictly before resolution; drop stale prices (last trade older than 24h)."""
    raise NotImplementedError


def stage_core_test():
    """Owner: ___. Reliability table by bad/good, premium by horizon and price bin, clustered logit
    regression (H1-H3). Uses reliability_table, mean_premium, calibration_regression."""
    raise NotImplementedError


def stage_ml():
    """Owner: ___. Gradient boosting of the outcome on price + covariates; mispricing = price - predicted
    probability; leave-one-event-out CV; compare with the price-only model; bootstrap by event."""
    raise NotImplementedError


def stage_btc_extension():
    """Owner: ___. Polymarket Bitcoin contracts vs option-implied probabilities. First check whether
    historical option chains are available for free (Gate 1, 11 Nov)."""
    raise NotImplementedError


def stage_figures():
    """Owner: all. Final figures for the slides, saved to data/figures/ (title, axes, N, source)."""
    raise NotImplementedError


STAGES = {
    "calendar": stage_calendar, "kalshi": stage_kalshi, "polymarket": stage_polymarket,
    "outcomes": stage_outcomes, "harmonise": stage_harmonise, "panel": stage_panel,
    "core_test": stage_core_test, "ml": stage_ml, "btc": stage_btc_extension,
    "figures": stage_figures,
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run one pipeline stage, or all in order.")
    ap.add_argument("stage", choices=[*STAGES, "all"])
    args = ap.parse_args(argv)
    todo = list(STAGES) if args.stage == "all" else [args.stage]
    for name in todo:
        try:
            print(f"[{name}] running")
            STAGES[name]()
        except NotImplementedError:
            print(f"[{name}] not implemented yet (TODO)")


if __name__ == "__main__":
    main()
