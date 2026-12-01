# Prompt used to build the dashboard

Tool: Claude Code (cloud session). The prompt was the assignment text, given verbatim:

> Choose one country whose economy you would like to monitor. Use ChatGPT Codex, Claude Code, or another AI coding agent to build a dashboard that helps answer your question and updates automatically as new data become available.
>
> 1. Select and present your data. Choose 4–8 relevant indicators that will help you visualize the country's performance. Use reliable primary sources, such as central banks, national statistical agencies, or international organizations. Avoid secondary sources such as social media. For each chart, report the units, data frequency, source, and latest observation date. Specify exchange rate quotation conventions and explain any transformations, such as growth rates or rebasing an index. Choose a sample period that provides enough context to interpret recent developments.
>
> 2. Automate and verify the refresh. Configure the dashboard to retrieve data and update its charts on a regular schedule. Display the date and time of the last successful refresh separately from the latest observation date. Check at least one observation from each series against its original source. Demonstrate a successful refresh using a screenshot or log. A successful refresh need not produce different values if the source has released no new data.
>
> 3. Submit your work: the dashboard, the prompt, and evidence of verification.

## Design decisions the agent made (and why)

| Decision | Choice |
|---|---|
| Country and question | United States: *Is the economy getting a soft landing, with inflation back to 2% and no recession?* |
| Indicators (8 charts, 10 series) | Real GDP growth, CPI / core CPI / core PCE inflation, unemployment, payroll gains, fed funds rate, 10y−2y Treasury spread, Broad dollar index, USD per euro |
| Retrieval | FRED CSV downloads (St. Louis Fed). One stable, keyless endpoint serving each agency's official numbers. Every chart names the originating agency (BEA, BLS, Fed Board, Treasury), and values are verified against those agencies directly. |
| Sample | January 2015 to today. This covers the pre-COVID baseline, the 2020 shock and the 2021–23 inflation episode, so recent moves have context. Buttons zoom to the last 5 or 2 years. |
| Transformations | CPI and core PCE shown as 12-month % change; payrolls as monthly change; GDP as published (q/q SAAR); spread = 10y − 2y |
| FX conventions | Broad index = foreign currency per USD (up = stronger dollar). EUR rate = USD per EUR (up = weaker dollar). Both are stated on the charts. |
| Schedule | GitHub Actions cron at 14:17 and 22:17 UTC daily, plus a manual "Run workflow" button |
| Refresh vs. observation date | Header shows *last successful refresh* (only advances when all series download); each chart shows its own *latest observation* |
