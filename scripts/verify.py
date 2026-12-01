#!/usr/bin/env python3
"""Cross-check the dashboard's data against each ORIGINATING agency.

For every series, the latest value downloaded from FRED (data/raw/*.csv) is
compared with the same observation taken straight from the primary source:

  BEA     NIPA flat files (apps.bea.gov/national/Release/TXT/)      GDP, core PCE
  BLS     Public Data API v2 (api.bls.gov)                          CPI, core CPI, unemployment, payrolls
  Fed     Data Download Program, H.15 (federalreserve.gov)          fed funds rate
  Fed     H.10 weekly release table (federalreserve.gov)            broad dollar index, USD/EUR
  Treasury Daily Treasury Par Yield Curve CSV (home.treasury.gov)   10y − 2y spread

Writes evidence/verification_results.csv and evidence/verification_results.md.
A check that cannot reach its source is reported as NOT CHECKED, never as a pass.
Set BLS_API_KEY (free registration at bls.gov) to raise the BLS API daily limit.
"""
import csv
import io
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
EVID = ROOT / "evidence"
UA = "Mozilla/5.0 (compatible; us-macro-dashboard-verify/1.0)"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def get(url, data=None, headers=None, timeout=120):
    h = {"User-Agent": UA, **(headers or {})}
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def fred_latest(sid):
    rows = [r for r in csv.reader(io.StringIO((RAW / f"{sid}.csv").read_text()))][1:]
    rows = [(d, float(v)) for d, v in rows if v.strip() not in ("", ".")]
    return rows[-1]


def fred_value(sid, date):
    for d, v in csv.reader(io.StringIO((RAW / f"{sid}.csv").read_text())):
        if d == date and v.strip() not in ("", "."):
            return float(v)
    return None


# ---------- primary-source readers: each returns (value, source_url) ----------

_bea_cache = {}
def bea(code, period, freq):
    url = f"https://apps.bea.gov/national/Release/TXT/NipaData{freq}.txt"
    if url not in _bea_cache:
        _bea_cache[url] = get(url, timeout=300)
    for line in _bea_cache[url].splitlines():
        if line.startswith(code + ","):
            c, p, v = next(csv.reader([line]))
            if c == code and p == period:
                return float(v.replace(",", "")), url + f"  (series {code}, period {period})"
    raise LookupError(f"{code} {period} not in BEA file")


_bls_cache = {}
def bls(series_id, date):
    if not _bls_cache:
        ids = ["CUSR0000SA0", "CUSR0000SA0L1E", "LNS14000000", "CES0000000001"]
        y = datetime.now(timezone.utc).year
        body = {"seriesid": ids, "startyear": str(y - 1), "endyear": str(y)}
        if os.environ.get("BLS_API_KEY"):
            body["registrationkey"] = os.environ["BLS_API_KEY"]
        resp = json.loads(get("https://api.bls.gov/publicAPI/v2/timeseries/data/",
                              data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}))
        if resp.get("status") != "REQUEST_SUCCEEDED":
            raise RuntimeError("BLS API: " + " ".join(resp.get("message", []))[:160])
        for s in resp["Results"]["series"]:
            _bls_cache[s["seriesID"]] = {f"{o['year']}-{o['period'][1:]}-01": float(o["value"])
                                         for o in s["data"] if o["value"] not in ("-", "")}
    return _bls_cache[series_id][date], f"https://data.bls.gov/timeseries/{series_id}"


def fed_h15_effr(date):
    url = ("https://www.federalreserve.gov/datadownload/Output.aspx?rel=H15&series=c5025f4bbbed155a6f17c587772ed69e"
           "&lastobs=30&from=&to=&filetype=csv&label=include&layout=seriescolumn")
    for row in csv.reader(io.StringIO(get(url))):
        if row and row[0] == date:
            return float(row[1]), "Fed H.15 Data Download Program, series RIFSPFF_N.D"
    raise LookupError(f"EFFR {date} not in H.15 download")


_h10 = None
def fed_h10(row_label, date):
    """Read the H.10 weekly release HTML table: rows like 'BROAD', '*EURO AREA'."""
    global _h10
    url = "https://www.federalreserve.gov/releases/h10/current/default.htm"
    if _h10 is None:
        html = get(url)
        year = re.search(r"Release Date:\s*\w+\s+\d+,\s*(\d{4})", html).group(1)
        heads = re.findall(r'<th id="a\d+">\s*([A-Z][a-z]{2})\.?\s+(\d+)\s*</th>', html)
        dates = [f"{year}-{MONTHS.index(m) + 1:02d}-{int(d):02d}" for m, d in heads]
        _h10 = {"dates": dates, "rows": {}}
        for m in re.finditer(r'<th[^>]*id="r\d+"[^>]*>(.*?)</th>(.*?)</tr>', html, re.S):
            label = re.sub(r"<[^>]+>|\s+", " ", m.group(1)).strip()
            vals = [re.sub(r"\s+", "", v) for v in re.findall(r"<td[^>]*>(.*?)</td>", m.group(2), re.S)]
            _h10["rows"][label] = vals[-len(dates):]
    key = next(k for k in _h10["rows"] if row_label in k.upper())
    i = _h10["dates"].index(date)
    return float(_h10["rows"][key][i]), f"{url}  (row '{key}', {date})"


_tsy = None
def treasury_spread(date):
    global _tsy
    y = date[:4]
    url = (f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
           f"{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv")
    if _tsy is None:
        _tsy = list(csv.DictReader(io.StringIO(get(url))))
    mdY = f"{date[5:7]}/{date[8:10]}/{y}"
    row = next(r for r in _tsy if r["Date"] == mdY)
    ten, two = float(row["10 Yr"]), float(row["2 Yr"])
    return round(ten - two, 2), f"Treasury daily par yield curve CSV ({mdY}: 10 Yr {ten} − 2 Yr {two})"


def q_period(date):
    return f"{date[:4]}Q{(int(date[5:7]) - 1) // 3 + 1}"


def m_period(date):
    return f"{date[:4]}M{date[5:7]}"


CHECKS = [
    # FRED id, primary-source reader(date) -> (value, url), agency
    ("A191RL1Q225SBEA", lambda d: bea("A191RL", q_period(d), "Q"), "BEA"),
    ("PCEPILFE",        lambda d: bea("DPCCRG", m_period(d), "M"), "BEA"),
    ("CPIAUCSL",        lambda d: bls("CUSR0000SA0", d), "BLS"),
    ("CPILFESL",        lambda d: bls("CUSR0000SA0L1E", d), "BLS"),
    ("UNRATE",          lambda d: bls("LNS14000000", d), "BLS"),
    ("PAYEMS",          lambda d: bls("CES0000000001", d), "BLS"),
    ("DFF",             fed_h15_effr, "Federal Reserve Board (H.15)"),
    ("T10Y2Y",          treasury_spread, "U.S. Treasury"),
    ("DTWEXBGS",        lambda d: fed_h10("BROAD", d), "Federal Reserve Board (H.10)"),
    ("DEXUSEU",         lambda d: fed_h10("EMU MEMBERS", d), "Federal Reserve Board (H.10)"),
]


def main():
    EVID.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    results = []
    for sid, reader, agency in CHECKS:
        date, fval = fred_latest(sid)
        try:
            pval, src = reader(date)
            diff = abs(fval - pval)
            status = "MATCH" if diff < 1e-9 else "MISMATCH"   # exact match at published precision
            results.append([sid, agency, date, fval, pval, round(diff, 6), status, src])
        except Exception as e:
            results.append([sid, agency, date, fval, "", "", "NOT CHECKED", f"{type(e).__name__}: {e}"[:200]])
        print(f"{results[-1][6]:<12} {sid:<16} {date}  dashboard={fval}  source={results[-1][4]}")

    with (EVID / "verification_results.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fred_id", "primary_source", "observation_date", "dashboard_value",
                    "primary_source_value", "abs_diff", "status", "primary_source_detail"])
        w.writerows(results)

    lines = [f"# Automated verification run — {now}", "",
             "| Series | Primary source | Obs. date | Dashboard (FRED) | Primary source | Status |",
             "|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4] if r[4] != '' else '—'} | **{r[6]}** |")
    lines += ["", "Source detail:", ""] + [f"- `{r[0]}`: {r[7]}" for r in results]
    (EVID / "verification_results.md").write_text("\n".join(lines) + "\n")
    n_bad = sum(r[6] == "MISMATCH" for r in results)
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.exit(main())
