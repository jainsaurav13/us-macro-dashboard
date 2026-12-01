#!/usr/bin/env python3
"""Download every indicator, apply transformations, and rebuild the dashboard.

Outputs
  data/raw/<FRED_ID>.csv     untouched source download (audit trail)
  data/dashboard_data.json   transformed series + metadata used by the page
  data/refresh_log.csv       one row per refresh attempt
  docs/index.html            the self-contained dashboard (served by GitHub Pages)

If a series fails to download, the previous copy is kept, the chart is flagged
"stale", and the run is logged as PARTIAL; the "last successful refresh"
timestamp only advances when every series downloads cleanly.

Standard library only, so it runs anywhere Python 3.9+ is installed.
"""
import csv
import io
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from series_config import CHARTS, FETCH_START, SAMPLE_START, FRED_CSV, FRED_PAGE  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DATA_JSON = ROOT / "data" / "dashboard_data.json"
LOG = ROOT / "data" / "refresh_log.csv"
TEMPLATE = ROOT / "templates" / "dashboard.html"
OUT = ROOT / "docs" / "index.html"

UA = "Mozilla/5.0 (compatible; us-macro-dashboard/1.0)"


def fetch_csv(series_id: str, retries: int = 4) -> str:
    url = FRED_CSV.format(id=series_id, start=FETCH_START)
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8")
            if not text.startswith("observation_date"):
                raise ValueError(f"unexpected response for {series_id}: {text[:80]!r}")
            return text
        except Exception as e:  # network error, HTTP error, bad payload
            last_err = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"{series_id}: {last_err}")


def parse(text: str):
    """FRED CSV -> list of (date_str, float). Missing values ('' or '.') dropped."""
    rows = list(csv.reader(io.StringIO(text)))[1:]
    out = []
    for d, v in rows:
        v = v.strip()
        if v in ("", "."):
            continue
        out.append((d, float(v)))
    return out


def transform(obs, how):
    if how == "level":
        return obs
    if how == "diff":
        return [(obs[i][0], obs[i][1] - obs[i - 1][1]) for i in range(1, len(obs))]
    if how == "yoy":
        # monthly data: compare with the observation dated exactly 12 months earlier
        by_date = dict(obs)
        out = []
        for d, v in obs:
            y, m = int(d[:4]), d[5:]
            prev = by_date.get(f"{y - 1}{d[4:]}")
            if prev:
                out.append((d, 100.0 * (v / prev - 1.0)))
        return out
    raise ValueError(how)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc)
    previous = json.loads(DATA_JSON.read_text()) if DATA_JSON.exists() else {}
    prev_charts = {c["key"]: c for c in previous.get("charts", [])}

    charts_out, failures, changed = [], [], []
    for chart in CHARTS:
        c = {k: v for k, v in chart.items() if k != "series"}
        c["series"], c["stale"] = [], False
        for s in chart["series"]:
            sid = s["id"]
            try:
                text = fetch_csv(sid)
                raw_path = RAW / f"{sid}.csv"
                if not raw_path.exists() or raw_path.read_text() != text:
                    changed.append(sid)
                raw_path.write_text(text)
                obs = parse(text)
                tr = [(d, round(v, 4)) for d, v in transform(obs, s["transform"]) if d >= SAMPLE_START]
                c["series"].append({
                    **s,
                    "fred_url": FRED_PAGE.format(id=sid),
                    "latest_raw": {"date": obs[-1][0], "value": obs[-1][1]},
                    "dates": [d for d, _ in tr],
                    "values": [v for _, v in tr],
                })
            except Exception as e:
                failures.append(f"{sid}: {e}")
                old = next((x for x in prev_charts.get(chart["key"], {}).get("series", []) if x["id"] == sid), None)
                if old:
                    c["series"].append(old)
                c["stale"] = True
        c["latest_date"] = max((x["dates"][-1] for x in c["series"] if x["dates"]), default=None)
        charts_out.append(c)

    finished = datetime.now(timezone.utc)
    ok = not failures
    stamp = finished.strftime("%Y-%m-%d %H:%M:%S UTC")
    data = {
        "country": "United States",
        "sample_start": SAMPLE_START,
        "last_attempt_utc": stamp,
        "last_success_utc": stamp if ok else previous.get("last_success_utc"),
        "last_status": "SUCCESS" if ok else "PARTIAL",
        "failures": failures,
        "charts": charts_out,
    }
    DATA_JSON.parent.mkdir(parents=True, exist_ok=True)
    DATA_JSON.write_text(json.dumps(data, indent=1))

    html = TEMPLATE.read_text().replace("/*__DATA__*/null", json.dumps(data))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html)

    new_log = not LOG.exists()
    with LOG.open("a", newline="") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["refresh_utc", "status", "series_ok", "series_failed", "seconds",
                        "series_with_new_data", "latest_observations", "errors"])
        n_series = sum(len(c["series"]) for c in CHARTS)
        latest = "; ".join(f"{c['key']}={c['latest_date']}" for c in charts_out)
        w.writerow([stamp, data["last_status"], n_series - len(failures), len(failures),
                    round((finished - started).total_seconds(), 1),
                    " ".join(changed) or "none", latest, " | ".join(failures)])

    print(f"[{stamp}] {data['last_status']}: {n_series - len(failures)}/{n_series} series OK; "
          f"new data in: {' '.join(changed) or 'none'}")
    for c in charts_out:
        s0 = c["series"][0] if c["series"] else None
        if s0:
            print(f"  {c['key']:<10} latest obs {c['latest_date']}  value {s0['values'][-1]}")
    for e in failures:
        print("  FAILED", e)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
