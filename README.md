# U.S. Economy Monitor

An auto-refreshing dashboard of 8 U.S. macro indicators that answers one question: **is the U.S. getting a soft landing?** That means inflation back to 2% without a recession.

* **Dashboard:** `docs/index.html` (self-contained; open it in a browser or serve it with GitHub Pages)
* **Prompt:** `PROMPT.md`
* **Verification and refresh evidence:** `VERIFICATION.md`, `evidence/`, `data/refresh_log.csv`

## Indicators

| # | Chart | Units / transformation | Freq. | Originating source |
|---|---|---|---|---|
| 1 | Real GDP growth | % q/q, SAAR (as published) | Q | BEA |
| 2 | CPI, core CPI, core PCE | 12-month % change of SA index | M | BLS, BEA |
| 3 | Unemployment rate | % of labor force, SA | M | BLS |
| 4 | Nonfarm payroll gains | monthly change, thousands, SA | M | BLS |
| 5 | Fed funds effective rate | % per year | D | Fed Board H.15 |
| 6 | 10y − 2y Treasury spread | percentage points | D | Treasury / H.15 |
| 7 | Broad dollar index | Jan 2006 = 100; foreign currency per USD, so ↑ = stronger USD | D | Fed Board H.10 |
| 8 | Euro | USD per EUR, so ↑ = weaker USD | D | Fed Board H.10 |

## Run it

```bash
python3 scripts/refresh.py   # download, transform, rebuild docs/index.html, append to data/refresh_log.csv
```

```bash
python3 scripts/verify.py    # compare latest values with BEA / BLS / Fed / Treasury directly
```

Python 3.9+ and the standard library only. Plotly is vendored in `docs/vendor/`.

## Make it update automatically

1. Push this folder to a GitHub repository.
2. **Settings → Actions → General → Workflow permissions:** choose *Read and write*.
3. **Settings → Pages:** deploy from branch `main`, folder `/docs`.
4. Optional: add a free BLS API key as the repository secret `BLS_API_KEY`.

`.github/workflows/refresh.yml` then runs every day at 14:17 and 22:17 UTC, commits the new data and evidence, and Pages republishes the dashboard. To trigger a run on demand, go to **Actions → Refresh dashboard data → Run workflow**.
