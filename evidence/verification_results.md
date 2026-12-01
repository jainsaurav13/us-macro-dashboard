# Automated verification run — 2026-12-01 05:15:47 UTC

| Series | Primary source | Obs. date | Dashboard (FRED) | Primary source | Status |
|---|---|---|---|---|---|
| `A191RL1Q225SBEA` | BEA | 2026-07-01 | 4.3 | 4.3 | **MATCH** |
| `PCEPILFE` | BEA | 2026-10-01 | 131.312 | 131.312 | **MATCH** |
| `CPIAUCSL` | BLS | 2026-10-01 | 337.476 | — | **NOT CHECKED** |
| `CPILFESL` | BLS | 2026-10-01 | 339.9 | — | **NOT CHECKED** |
| `UNRATE` | BLS | 2026-10-01 | 4.1 | — | **NOT CHECKED** |
| `PAYEMS` | BLS | 2026-10-01 | 159293.0 | — | **NOT CHECKED** |
| `DFF` | Federal Reserve Board (H.15) | 2026-11-27 | 3.88 | 3.88 | **MATCH** |
| `T10Y2Y` | U.S. Treasury | 2026-11-30 | 0.19 | 0.19 | **MATCH** |
| `DTWEXBGS` | Federal Reserve Board (H.10) | 2026-11-27 | 123.9881 | 123.9881 | **MATCH** |
| `DEXUSEU` | Federal Reserve Board (H.10) | 2026-11-23 | 1.0894 | 1.0894 | **MATCH** |

Source detail:

- `A191RL1Q225SBEA`: https://apps.bea.gov/national/Release/TXT/NipaDataQ.txt  (series A191RL, period 2026Q3)
- `PCEPILFE`: https://apps.bea.gov/national/Release/TXT/NipaDataM.txt  (series DPCCRG, period 2026M10)
- `CPIAUCSL`: RuntimeError: BLS API: Request could not be serviced, as the daily threshold for total number of requests allocated to the user with registration key  has been reached.
- `CPILFESL`: RuntimeError: BLS API: Request could not be serviced, as the daily threshold for total number of requests allocated to the user with registration key  has been reached.
- `UNRATE`: RuntimeError: BLS API: Request could not be serviced, as the daily threshold for total number of requests allocated to the user with registration key  has been reached.
- `PAYEMS`: RuntimeError: BLS API: Request could not be serviced, as the daily threshold for total number of requests allocated to the user with registration key  has been reached.
- `DFF`: Fed H.15 Data Download Program, series RIFSPFF_N.D
- `T10Y2Y`: Treasury daily par yield curve CSV (11/30/2026: 10 Yr 4.93 − 2 Yr 4.74)
- `DTWEXBGS`: https://www.federalreserve.gov/releases/h10/current/default.htm  (row '1) BROAD', 2026-11-27)
- `DEXUSEU`: https://www.federalreserve.gov/releases/h10/current/default.htm  (row '*EMU MEMBERS', 2026-11-23)
