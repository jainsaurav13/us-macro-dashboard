"""Indicator definitions for the U.S. macro dashboard.

Every series is downloaded from FRED (Federal Reserve Bank of St. Louis), which
redistributes the originating agency's official release unchanged. The
`origin` field names that agency, the primary source each value is verified
against in scripts/verify.py.
"""

SAMPLE_START = "2015-01-01"   # first date shown on the charts
FETCH_START = "2014-01-01"    # one extra year so 12-month % changes exist from 2015

FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}&cosd={start}"
FRED_PAGE = "https://fred.stlouisfed.org/series/{id}"

# Each chart: one or more FRED series plus a transformation.
#   transform: "level" | "yoy" (12-month % change) | "diff" (1-period change)
CHARTS = [
    {
        "key": "gdp",
        "title": "Real GDP growth",
        "kind": "bar",
        "units": "% change from previous quarter, seasonally adjusted annual rate (SAAR)",
        "frequency": "Quarterly",
        "transform_note": "None. BEA publishes this growth rate directly.",
        "origin": "U.S. Bureau of Economic Analysis (BEA), NIPA Table 1.1.1",
        "origin_url": "https://www.bea.gov/data/gdp/gross-domestic-product",
        "series": [{"id": "A191RL1Q225SBEA", "label": "Real GDP", "transform": "level"}],
        "zero_line": True,
        "decimals": 1,
        "suffix": "%",
    },
    {
        "key": "inflation",
        "title": "Inflation: CPI and core PCE",
        "kind": "line",
        "units": "% change from 12 months earlier",
        "frequency": "Monthly",
        "transform_note": "12-month % change computed from seasonally adjusted price indexes: "
                          "100 × (P[t] / P[t−12] − 1). Dashed line = Fed's 2% target (defined on PCE). "
                          "Gap: BLS published no October 2025 CPI (federal government shutdown), so the CPI "
                          "12-month changes for Oct 2025 and Oct 2026 cannot be computed: they are omitted "
                          "(the line bridges the gap) and nothing is interpolated.",
        "origin": "BLS (CPI-U, CPI-U less food & energy); BEA (PCE price index ex food & energy)",
        "origin_url": "https://www.bls.gov/cpi/",
        "series": [
            {"id": "CPIAUCSL", "label": "CPI (headline)", "transform": "yoy"},
            {"id": "CPILFESL", "label": "Core CPI", "transform": "yoy"},
            {"id": "PCEPILFE", "label": "Core PCE", "transform": "yoy"},
        ],
        "ref_line": {"y": 2.0, "label": "2% target"},
        "decimals": 1,
        "suffix": "%",
    },
    {
        "key": "unrate",
        "title": "Unemployment rate",
        "kind": "line",
        "units": "% of labor force, seasonally adjusted",
        "frequency": "Monthly",
        "transform_note": "None. No October 2025 value exists (survey not conducted during the federal government shutdown); the line bridges the gap.",
        "origin": "U.S. Bureau of Labor Statistics (BLS), Current Population Survey",
        "origin_url": "https://www.bls.gov/cps/",
        "series": [{"id": "UNRATE", "label": "Unemployment rate", "transform": "level"}],
        "decimals": 1,
        "suffix": "%",
    },
    {
        "key": "payrolls",
        "title": "Nonfarm payroll job gains",
        "kind": "bar",
        "units": "Monthly change, thousands of jobs, seasonally adjusted",
        "frequency": "Monthly",
        "transform_note": "First difference of the payroll employment level: E[t] − E[t−1]. "
                          "Y-axis clipped to ±1,500k so normal months are readable; "
                          "the 2020 pandemic swings are labelled off-scale.",
        "origin": "U.S. Bureau of Labor Statistics (BLS), Current Employment Statistics",
        "origin_url": "https://www.bls.gov/ces/",
        "series": [{"id": "PAYEMS", "label": "Payroll change", "transform": "diff"}],
        "zero_line": True,
        "clip": [-1500, 1500],
        "decimals": 0,
        "suffix": "k",
    },
    {
        "key": "policy",
        "title": "Federal funds effective rate",
        "kind": "line",
        "units": "% per year",
        "frequency": "Daily (7 days a week; weekends carry the prior business day)",
        "transform_note": "None.",
        "origin": "Board of Governors of the Federal Reserve System, H.15 (data from the New York Fed)",
        "origin_url": "https://www.federalreserve.gov/releases/h15/",
        "series": [{"id": "DFF", "label": "Fed funds rate", "transform": "level"}],
        "decimals": 2,
        "suffix": "%",
    },
    {
        "key": "curve",
        "title": "Yield curve: 10-year minus 2-year Treasury",
        "kind": "line",
        "units": "Percentage points",
        "frequency": "Daily (business days)",
        "transform_note": "Spread = 10-year constant-maturity yield − 2-year constant-maturity yield. "
                          "Below zero = inverted curve, historically a recession warning.",
        "origin": "U.S. Department of the Treasury, Daily Treasury Par Yield Curve (via Fed H.15)",
        "origin_url": "https://home.treasury.gov/resource-center/data-chart-center/interest-rates",
        "series": [{"id": "T10Y2Y", "label": "10y − 2y spread", "transform": "level"}],
        "zero_line": True,
        "decimals": 2,
        "suffix": " pp",
    },
    {
        "key": "dollar",
        "title": "Trade-weighted U.S. dollar (Broad index)",
        "kind": "line",
        "units": "Index, January 2006 = 100 (nominal)",
        "frequency": "Daily (business days)",
        "transform_note": "None; index base set by the Fed. Quotation: foreign currency per U.S. dollar, "
                          "trade-weighted — a HIGHER value means a STRONGER dollar.",
        "origin": "Board of Governors of the Federal Reserve System, H.10 Foreign Exchange Rates",
        "origin_url": "https://www.federalreserve.gov/releases/h10/",
        "series": [{"id": "DTWEXBGS", "label": "Broad dollar index", "transform": "level"}],
        "decimals": 2,
        "suffix": "",
    },
    {
        "key": "eurusd",
        "title": "Euro exchange rate",
        "kind": "line",
        "units": "U.S. dollars per 1 euro (USD/EUR), noon buying rate in New York",
        "frequency": "Daily (business days)",
        "transform_note": "None. Quotation: U.S. dollars per euro — a HIGHER value means a WEAKER dollar "
                          "(the opposite direction to the Broad index above).",
        "origin": "Board of Governors of the Federal Reserve System, H.10 Foreign Exchange Rates",
        "origin_url": "https://www.federalreserve.gov/releases/h10/",
        "series": [{"id": "DEXUSEU", "label": "USD per EUR", "transform": "level"}],
        "decimals": 4,
        "suffix": "",
    },
]
