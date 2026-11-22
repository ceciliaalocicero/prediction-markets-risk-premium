"""
FOMC meeting calendar (federalreserve.gov) -> data/raw/fed/fomc_meetings.csv

One row per scheduled meeting: year, month label, day range, decision date (last day of the
meeting; the statement is released at 14:00 ET that day), and whether projections (SEP) were
published (* on the Fed page). Notation votes are dropped.
Needed because Kalshi Fed contracts do not always close on the decision day (2021 contracts
close two days before), so close_time cannot be used as the announcement time.
"""
import os, re, calendar
import requests, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "raw", "fed"); os.makedirs(OUT, exist_ok=True)
html = requests.get("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm", timeout=60).text

MONTHS = {m: i for i, m in enumerate(calendar.month_name) if m}
rows = []
parts = re.split(r'(\d{4}) FOMC Meetings</a>', html)       # [before, year, panel, year, panel, ...]
for year, panel in zip(parts[1::2], parts[2::2]):
    for month, days in re.findall(r'fomc-meeting__month[^>]*>\s*<strong>([^<]+)</strong>.*?'
                                  r'fomc-meeting__date[^>]*>([^<]+)<', panel, flags=re.S):
        days = days.strip()
        if "notation" in days.lower() or "unscheduled" in days.lower():
            continue
        last_month = month.split("/")[-1].strip()
        last_month = next(v for k, v in MONTHS.items() if k.startswith(last_month[:3]))
        last_day = int(re.findall(r"\d+", days)[-1])
        rows.append({"year": int(year), "month_label": month.strip(), "days": days.replace("*", ""),
                     "sep": days.endswith("*"),
                     "decision_date": pd.Timestamp(int(year), last_month, last_day).date()})

df = pd.DataFrame(rows).drop_duplicates("decision_date").sort_values("decision_date")
df.to_csv(os.path.join(OUT, "fomc_meetings.csv"), index=False)
print(len(df), "meetings", df.decision_date.min(), "->", df.decision_date.max())
print(df.groupby("year").size().to_dict())
