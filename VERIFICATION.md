# Evidence of verification

Run date: 1 December 2026. Everything below was produced by the scripts in this repository; raw outputs are in `evidence/` and `data/`.

## 1. Data checks: each series against its original source

`scripts/verify.py` takes the latest value the dashboard downloaded (from FRED) and pulls the same observation straight from the agency that publishes it. A match means identical to the published precision.

| # | Series (FRED ID) | Original source checked | Obs. date | Dashboard | Original source | Result |
|---|---|---|---|---|---|---|
| 1 | Real GDP growth (`A191RL1Q225SBEA`) | BEA NIPA flat file `NipaDataQ.txt`, series A191RL | 2026 Q3 | 4.3 | 4.3 | ✅ Match |
| 2 | Core PCE price index (`PCEPILFE`) | BEA NIPA flat file `NipaDataM.txt`, series DPCCRG | Oct 2026 | 131.312 | 131.312 | ✅ Match |
| 3 | CPI-U (`CPIAUCSL`) | BLS API, CUSR0000SA0 | Oct 2026 | 337.476 | 337.476 | ✅ Match (§1a) |
| 4 | Core CPI (`CPILFESL`) | BLS API, CUSR0000SA0L1E | Oct 2026 | 339.900 | 339.900 | ✅ Match (§1a) |
| 5 | Unemployment rate (`UNRATE`) | BLS API, LNS14000000 | Oct 2026 | 4.1 | 4.1 | ✅ Match (§1a) |
| 6 | Nonfarm payrolls (`PAYEMS`) | BLS API, CES0000000001 | Oct 2026 | 159,293 | 159,293 | ✅ Match (§1a) |
| 7 | Fed funds effective rate (`DFF`) | Federal Reserve Board, H.15 Data Download, RIFSPFF_N.D | 27 Nov 2026 | 3.88 | 3.88 | ✅ Match |
| 8 | 10y − 2y spread (`T10Y2Y`) | U.S. Treasury daily par yield curve CSV: 10 Yr 4.93 − 2 Yr 4.74 | 30 Nov 2026 | 0.19 | 0.19 | ✅ Match |
| 9 | Broad dollar index (`DTWEXBGS`) | Federal Reserve Board, H.10 weekly release table, row "1) BROAD" | 27 Nov 2026 | 123.9881 | 123.9881 | ✅ Match |
| 10 | USD per euro (`DEXUSEU`) | Federal Reserve Board, H.10 weekly release table, row "EMU MEMBERS" | 23 Nov 2026 | 1.0894 | 1.0894 | ✅ Match |

### 1a. The four BLS series

BLS blocks automated access from the cloud machine the dashboard was built on. Its API's shared daily quota was used up, and its flat-file server returns "Access Denied" to scripts. On that machine these four rows were recorded as **NOT CHECKED**, not passed.

They were then checked in the first GitHub Actions run, [run 46582516978](https://github.com/jainsaurav13/us-macro-dashboard/actions/runs/46582516978) on 2026-12-01 05:23 UTC. That run queried the BLS Public Data API (series CUSR0000SA0, CUSR0000SA0L1E, LNS14000000, CES0000000001) and all four match exactly. See `evidence/verification_results.md`, which every scheduled run regenerates.

To check by hand, open these pages and compare the October 2026 values:
* CPI-U, SA: https://data.bls.gov/timeseries/CUSR0000SA0 (337.476)
* Core CPI, SA: https://data.bls.gov/timeseries/CUSR0000SA0L1E (339.900)
* Unemployment rate: https://data.bls.gov/timeseries/LNS14000000 (4.1)
* Total nonfarm, SA, thousands: https://data.bls.gov/timeseries/CES0000000001 (159,293). The dashboard's monthly change is +165k (159,293 − 159,128).

## 2. Transformation checks

| Check | Result |
|---|---|
| Core PCE 12-month % change, Oct 2026, computed by the dashboard: 100 × (131.312 / 127.165 − 1) | **3.26%**. BEA's own published figure (series BPCCRO, 2026M10) is **3.3%**. ✅ Consistent after rounding. |
| Yield spread computed from Treasury's 10 Yr and 2 Yr yields (4.93 − 4.74) | **0.19 pp**, matching the FRED/H.15 spread. ✅ |
| Payroll change, Oct 2026 = 159,293 − 159,128 | **+165k**, matching the chart. ✅ |

**Data gap found during checking:** BLS published no October 2025 CPI or household-survey data because of the federal government shutdown. The October 2025 values are blank in the BLS/FRED files. The dashboard therefore cannot compute 12-month CPI changes for October 2025 or October 2026. It shows the latest computable CPI inflation (September 2026) and flags the gap on the chart; nothing is interpolated. Core PCE (BEA) has no gap.

## 3. Successful refresh

`data/refresh_log.csv` records one row per run. The excerpt below is from this build:

```
refresh_utc,status,series_ok,series_failed,seconds,series_with_new_data,latest_observations
2026-12-01 05:13:21 UTC,SUCCESS,10,0,4.4,A191RL1Q225SBEA CPIAUCSL CPILFESL PCEPILFE UNRATE PAYEMS DFF T10Y2Y DTWEXBGS DEXUSEU,gdp=2026-07-01; inflation=2026-10-01; ...
2026-12-01 05:16:36 UTC,SUCCESS,10,0,2.4,none,gdp=2026-07-01; inflation=2026-10-01; ...
```

* The first run downloaded all 10 series (`series_with_new_data` lists them all).
* Later runs also **succeeded** but found no new release (`none`). The values stay the same while the *last successful refresh* timestamp moves forward, which is the expected behaviour.
* The dashboard header shows **Last successful refresh: 2026-12-01 05:16:36 UTC**, separate from each chart's **Latest obs.** date (for example, GDP 2026 Q3 and the fed funds rate 27 Nov 2026). See `evidence/refresh_status_closeup.png`.
* **Scheduled automation:** the GitHub Actions workflow ran successfully ([run 46582516978](https://github.com/jainsaurav13/us-macro-dashboard/actions/runs/46582516978)). Every step passed: download, verification and commit. The bot then committed `Data refresh 2026-12-01 05:23 UTC`, which added the log row `2026-12-01 05:23:03 UTC,SUCCESS,10,0,…,none`. The job runs again at 14:17 and 22:17 UTC every day.
* **Failure handling, tested in a scratch copy with the data URL deliberately broken:** status became `PARTIAL`, all 8 charts were flagged stale and kept their previous data, and *last successful refresh* did not move (`05:16:36`) while *last attempt* did (`05:16:59`).
