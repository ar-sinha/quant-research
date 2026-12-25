# Methodology, study 001

**Reproduce:** `pip install -r requirements.txt`, add the data files described in [data/README.md](data/README.md), then run `./run.sh`. Step by step, from `scripts/`: `python 02_returns.py ..`, `python 03_pe.py ..`, `python 04_checks.py ..`, `python 05_charts.py ..`

## Data
- Source: [NSE Indices historical data](https://www.niftyindices.com/reports/historical-data), as of 24 December 2026. The raw data is not republished here.
- TRI: Nifty 50 from 1999-06-30, Nifty 100 from 2003-01-01, others from 2005-04-01. PE: 1999-01-01, 2005-12-01, 2016-04-01 (Midcap 150, Smallcap 250), 2021-05-10 (Microcap 250).
- Checks: no missing TRI or closing values, no conflicting duplicate dates, no gap over 6 days. TRI return minus price return was compared daily and by year. PE is blank on 173 Smallcap 250 days, 24 Midcap 150 days and 1 Microcap 250 day.
- Cash: Nifty 1D Rate Index from January 2011. Before that, an assumed 6% a year. (FRED was tried for a 3-month rate and served a bot check instead of data.)

## Returns
- CAGR from first to last daily TRI value. Volatility, Sharpe and Sortino from month-end returns. Drawdown and recovery from daily values.
- Rolling returns: every trading day as start, end = last value on or before start plus n years, annualised.
- Bootstrap: 5,000 circular 12-month-block resamples of monthly log returns, all five indices resampled together.

## PE test
- Signal: last PE in the month. Forward return: TRI over the next h months, h in 1, 3, 6, 12, 24, 36, 60. Last complete month: November 2026.
- Regressions use earnings yield (1/PE). Blank PE is treated as zero yield, meaning dearest.
- Null: PE has no predictive power. One-sided alternative: cheap leads to higher returns. p-values come from 3,000 simulations in which the signal is an AR(1) with bias-adjusted persistence, and return and signal shocks are drawn jointly. This allows for overlapping windows, persistence and Stambaugh bias.
- 2021 splice (Nifty 50 and 100): PE before 2021-03-31 is multiplied by the one-day PE change on that date net of the price move (0.830 and 0.864). Not done for the others, because their pre-2021 PE is dominated by losses. PB is the cross-check.
- Buckets use full-sample quintiles, which involves hindsight. `pe_buckets.csv` also holds a real-time version ranked only on past data.
- Out-of-sample R2: expanding regression with a non-negative slope against the expanding mean, first forecast after 60 months plus the horizon.

## Trading rules
- Month-end signal applied to the following month. Percentile ranked on past data only, after 60 months of history. 0.1% cost per switch.
- Assumed tax: 20% on gains held under 12 months, 12.5% beyond, no exemption, no loss offset. Tax on cash interest is ignored, which flatters the PE rules.
